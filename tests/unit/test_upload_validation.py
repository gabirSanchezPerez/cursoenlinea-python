import io
import struct
import tempfile
from pathlib import Path
from zipfile import ZipFile

import pytest
from django.core.exceptions import ValidationError
from django.core.files.base import File
from django.core.files.uploadedfile import SimpleUploadedFile
from django.core.files.uploadhandler import StopUpload
from PIL import Image

PDF = b"%PDF-1.7\n1 0 obj\n<<>>\nendobj\n%%EOF\n"


def box(tag, data):
    return struct.pack(">I4s", len(data) + 8, tag) + data


MP4 = (
    box(b"ftyp", b"isom\0\0\0\0isommp42")
    + box(b"moov", box(b"trak", b"track"))
    + box(b"mdat", b"frames")
)


def office_payload(part, content_type):
    stream = io.BytesIO()
    with ZipFile(stream, "w") as archive:
        archive.writestr(part, "<part/>")
        archive.writestr(
            "[Content_Types].xml",
            '<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">'
            f'<Override PartName="/{part}" ContentType="{content_type}"/></Types>',
        )
    return stream.getvalue()


@pytest.mark.parametrize(
    ("category", "name", "payload", "expected"),
    [
        ("video", "movie.MP4", MP4, "video/mp4"),
        ("document", "guide.pdf", PDF, "application/pdf"),
        ("submission", "essay.pdf", PDF, "application/pdf"),
        (
            "document",
            "guide.docx",
            office_payload(
                "word/document.xml",
                "application/vnd.openxmlformats-officedocument.wordprocessingml.document.main+xml",
            ),
            "application/vnd.openxmlformats-officedocument.wordprocessingml.document",
        ),
        (
            "document",
            "guide.pptx",
            office_payload(
                "ppt/presentation.xml",
                "application/vnd.openxmlformats-officedocument.presentationml.presentation.main+xml",
            ),
            "application/vnd.openxmlformats-officedocument.presentationml.presentation",
        ),
    ],
)
def test_valid_upload_types_are_detected_from_contents(
    category, name, payload, expected
):
    from apps.materials.validators import validate_upload

    file = SimpleUploadedFile(name, payload, content_type="application/octet-stream")
    assert validate_upload(file, category) == expected
    assert file.tell() == 0


@pytest.mark.parametrize(("image_format", "ext"), [("JPEG", "jpg"), ("PNG", "png")])
def test_submission_images_use_pillow(image_format, ext):
    from apps.materials.validators import validate_upload

    content = io.BytesIO()
    Image.new("RGB", (2, 2)).save(content, image_format)
    uploaded = SimpleUploadedFile(f"answer.{ext}", content.getvalue())
    assert validate_upload(uploaded, "submission") == f"image/{image_format.lower()}"
    with pytest.raises(ValidationError):
        validate_upload(uploaded, "document")


@pytest.mark.parametrize(
    ("category", "name", "payload"),
    [
        ("document", "fake.pdf", b"%PDF-1.7\nwithout eof"),
        ("document", "fake.pdf", MP4),
        ("document", "fake.docx", office_payload("word/document.xml", "text/plain")),
        ("document", "fake.pptx", b"PK\x03\x04bad ZIP data"),
        ("video", "fake.mp4", box(b"ftyp", b"isom\0\0\0\0isom")),
        ("video", "truncated.mp4", MP4[:-1]),
        ("video", "wrong.pdf", PDF),
        ("submission", "fake.png", b"\x89PNG\r\n\x1a\n"),
    ],
)
def test_invalid_signatures_structures_and_extensions_are_rejected(
    category, name, payload
):
    from apps.materials.validators import validate_upload

    file = SimpleUploadedFile(name, payload)
    with pytest.raises(ValidationError):
        validate_upload(file, category)
    assert file.tell() == 0


@pytest.mark.parametrize(
    ("category", "name", "limit"),
    [
        ("video", "movie.mp4", 200_000_000),
        ("document", "guide.pdf", 20_000_000),
        ("submission", "answer.pdf", 20_000_000),
    ],
)
def test_limit_in_bytes_is_inclusive(category, name, limit):
    from apps.materials.validators import validate_upload

    for length in (limit, limit + 1):
        with tempfile.TemporaryFile() as stream:
            if category == "video":
                header = MP4[: -len(box(b"mdat", b"frames"))]
                stream.write(
                    header + struct.pack(">I4s", length - len(header), b"mdat")
                )
                end = b"x"
            else:
                stream.write(PDF[:-6])
                end = b"%%EOF\n"
            stream.seek(length - len(end))
            stream.write(end)
            upload = File(stream, name=name)
            if length == limit:
                assert validate_upload(upload, category)
            else:
                with pytest.raises(ValidationError):
                    validate_upload(upload, category)


@pytest.fixture
def upload_roots(settings, tmp_path):
    settings.PRIVATE_MEDIA_ROOT = tmp_path / "private"
    settings.FILE_UPLOAD_TEMP_DIR = tmp_path / "uploads"
    return Path(settings.FILE_UPLOAD_TEMP_DIR), Path(settings.PRIVATE_MEDIA_ROOT)


def start_file(handler):
    handler.new_file("file", "guide.pdf", "application/pdf", None)


def test_handler_spools_one_file_and_removes_it_when_closed(upload_roots):
    from apps.materials.upload_handlers import PrivateUploadHandler

    temporary, permanent = upload_roots
    handler = PrivateUploadHandler(category="document")
    start_file(handler)
    assert handler.receive_data_chunk(PDF, 0) is None
    uploaded = handler.file_complete(len(PDF))
    assert uploaded.read() == PDF
    assert len(list(temporary.iterdir())) == 1
    assert not permanent.exists()
    uploaded.close()
    uploaded.close()
    assert not any(temporary.iterdir())


@pytest.mark.parametrize(
    "failure", ("too_large", "second_file", "invalid", "interrupted")
)
def test_handler_discards_spool_on_errors(upload_roots, failure):
    from apps.materials.upload_handlers import PrivateUploadHandler

    temporary, permanent = upload_roots
    handler = PrivateUploadHandler(category="document")
    start_file(handler)
    if failure == "too_large":
        with pytest.raises(StopUpload):
            handler.receive_data_chunk(PDF, 20_000_000)
    elif failure == "second_file":
        handler.receive_data_chunk(PDF, 0)
        handler.file_complete(len(PDF))
        with pytest.raises(StopUpload):
            start_file(handler)
    elif failure == "invalid":
        handler.receive_data_chunk(b"bad", 0)
        with pytest.raises(StopUpload):
            handler.file_complete(3)
    else:
        handler.upload_interrupted()
    assert not any(temporary.iterdir())
    assert not permanent.exists()
    if failure != "interrupted":
        assert isinstance(handler.error, ValidationError)
