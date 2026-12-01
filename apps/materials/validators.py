import re
import struct
import warnings
import zlib
from pathlib import PurePath
from xml.etree import ElementTree
from zipfile import BadZipFile, ZipFile

from django.core.exceptions import ValidationError
from django.utils.translation import gettext_lazy as _
from PIL import Image

UPLOAD_LIMITS = {"video": 200_000_000, "document": 20_000_000, "submission": 20_000_000}

_OFFICE_PREFIX = "application/vnd.openxmlformats-officedocument."
_MIME_TYPES = {
    ".mp4": "video/mp4",
    ".pdf": "application/pdf",
    ".docx": _OFFICE_PREFIX + "wordprocessingml.document",
    ".pptx": _OFFICE_PREFIX + "presentationml.presentation",
    ".jpg": "image/jpeg",
    ".png": "image/png",
}
_EXTENSIONS = {
    "video": (".mp4",),
    "document": (".pdf", ".docx", ".pptx"),
    "submission": (".pdf", ".docx", ".jpg", ".png"),
}
_OFFICE_PARTS = {".docx": "word/document.xml", ".pptx": "ppt/presentation.xml"}
_CONTENT_TYPES_NS = "{http://schemas.openxmlformats.org/package/2006/content-types}"
_ZIP_END = struct.Struct("<4s4H2IH")
_MP4_BRANDS = {b"isom", b"mp41", b"mp42", b"avc1", b"M4V ", b"dash", b"MSNV"}


def validate_upload(upload, category):
    """Return the MIME type determined by the permitted extension and file content."""
    extension = PurePath(upload.name).suffix.lower()
    if extension not in _EXTENSIONS[category]:
        raise ValidationError(_("La extensión del archivo no está permitida."))
    try:
        size = upload.seek(0, 2)
        if not 0 < size <= UPLOAD_LIMITS[category]:
            raise ValidationError(_("El tamaño del archivo no está permitido."))
        valid = _matches_content(upload, extension, size)
        if not valid:
            raise ValidationError(
                _("El contenido del archivo no coincide con su extensión.")
            )
        return _MIME_TYPES[extension]
    finally:
        upload.seek(0)


def _matches_content(upload, extension, size):
    upload.seek(0)
    if extension == ".pdf":
        if not re.fullmatch(rb"%PDF-(?:1\.[0-7]|2\.0)", upload.read(8)):
            return False
        upload.seek(max(0, size - 1024))
        return upload.read(1024).rstrip().endswith(b"%%EOF")
    if extension == ".mp4":
        return _matches_mp4(upload, size)
    if extension in _OFFICE_PARTS:
        return _matches_office(upload, extension, size)
    return _matches_image(upload, "JPEG" if extension == ".jpg" else "PNG")


def _matches_mp4(upload, size):
    required = {b"ftyp", b"moov", b"mdat"}
    offset = 0
    for _box_index in range(4096):
        if offset == size:
            return not required
        upload.seek(offset)
        header = upload.read(8)
        if len(header) != 8:
            return False
        box_size, tag = struct.unpack(">I4s", header)
        header_size = 8
        if box_size == 1:
            extended = upload.read(8)
            if len(extended) != 8:
                return False
            box_size = int.from_bytes(extended, "big")
            header_size = 16
        elif box_size == 0:
            box_size = size - offset
        if not header_size <= box_size <= size - offset:
            return False
        payload_size = box_size - header_size
        if tag == b"ftyp" and not _valid_mp4_brands(upload, payload_size):
            return False
        if payload_size:
            required.discard(tag)
        offset += box_size
    return offset == size and not required


def _valid_mp4_brands(upload, size):
    if not 8 <= size <= 4096 or size % 4 != 0:
        return False
    data = upload.read(size)
    return any(
        brand in _MP4_BRANDS or re.fullmatch(rb"iso[2-9]", brand)
        for brand in (data[:4], *(data[i : i + 4] for i in range(8, size, 4)))
    )


def _bounded_zip_directory(upload, size):
    tail_start = max(0, size - _ZIP_END.size - 65_535)
    upload.seek(tail_start)
    tail = upload.read()
    end = len(tail)
    while (offset := tail.rfind(b"PK\x05\x06", 0, end)) >= 0:
        end = offset
        if len(tail) - offset < _ZIP_END.size:
            continue
        _, disk, directory_disk, on_disk, total, length, start, comment = (
            _ZIP_END.unpack_from(tail, offset)
        )
        if offset + _ZIP_END.size + comment == len(tail):
            return (
                disk == directory_disk == 0
                and 0 < total == on_disk <= 4096
                and 0 < length <= 2 * 1024 * 1024
                and start + length == tail_start + offset
            )
    return False


def _matches_office(upload, extension, size):
    if not _bounded_zip_directory(upload, size):
        return False
    part = _OFFICE_PARTS[extension]
    try:
        with ZipFile(upload) as archive:
            entries = archive.infolist()
            if len(entries) > 4096 or len({entry.filename for entry in entries}) != len(
                entries
            ):
                return False
            if archive.getinfo(part).file_size == 0:
                return False
            manifest = archive.getinfo("[Content_Types].xml")
            if manifest.file_size > 1024 * 1024:
                return False
            with archive.open(manifest) as stream:
                content = stream.read(1024 * 1024 + 1)
            if b"<!DOCTYPE" in content.replace(b"\0", b"").upper():
                return False
            root = ElementTree.fromstring(content)
    except (
        BadZipFile,
        LookupError,
        OSError,
        RuntimeError,
        ElementTree.ParseError,
        zlib.error,
    ):
        return False
    return root.tag == f"{_CONTENT_TYPES_NS}Types" and any(
        item.get("PartName") == f"/{part}"
        and item.get("ContentType") == _MIME_TYPES[extension] + ".main+xml"
        for item in root.findall(f"{_CONTENT_TYPES_NS}Override")
    )


def _matches_image(upload, format_name):
    try:
        with warnings.catch_warnings():
            warnings.simplefilter("error", Image.DecompressionBombWarning)
            with Image.open(upload, formats=[format_name]) as image:
                image.verify()
    except (
        OSError,
        SyntaxError,
        ValueError,
        Image.DecompressionBombError,
        Image.DecompressionBombWarning,
    ):
        return False
    return True
