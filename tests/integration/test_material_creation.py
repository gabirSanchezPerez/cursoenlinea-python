import hashlib
import struct

import pytest
from django.core.exceptions import PermissionDenied, ValidationError
from django.core.files.storage import storages
from django.core.files.uploadedfile import SimpleUploadedFile
from django.db import IntegrityError, connection, transaction

from apps.accounts.models import User
from apps.courses.models import Subject, TeachingAssignment
from apps.materials.models import Material

pytestmark = pytest.mark.django_db(transaction=True)
PDF = b"%PDF-1.7\n1 0 obj\n<<>>\nendobj\n%%EOF\n"
VIDEO_ID = "AbCd1234_-Z"


def video_bytes():
    boxes = (
        (b"ftyp", b"isom\0\0\0\0isommp42"),
        (b"moov", struct.pack(">I4s", 13, b"trak") + b"track"),
        (b"mdat", b"frames"),
    )
    return b"".join(
        struct.pack(">I4s", len(data) + 8, name) + data for name, data in boxes
    )


@pytest.fixture
def context(settings, tmp_path):
    assert connection.vendor == "mysql"
    settings.PRIVATE_MEDIA_ROOT = tmp_path / "permanent"
    settings.FILE_UPLOAD_TEMP_DIR = tmp_path / "spool"
    settings.STORAGES = settings.STORAGES.copy()
    admin = User.objects.create(username="admin", role="ADMIN")
    teacher = User.objects.create(username="teacher", role="TEACHER")
    outsider = User.objects.create(username="outsider", role="TEACHER")
    subject = Subject.objects.create(title="Laboratorio", created_by=admin)
    TeachingAssignment.objects.create(
        subject=subject, teacher=teacher, assigned_by=admin
    )
    return teacher, outsider, subject


def test_youtube_creation_persists_only_the_video_id(context, settings):
    from apps.materials.services import create_youtube_material

    teacher, _, subject = context
    material = create_youtube_material(
        teacher,
        subject_id=subject.pk,
        title=" Huella ",
        youtube=f"https://youtu.be/{VIDEO_ID}?t=5",
    )
    material.refresh_from_db()
    assert material.kind == Material.Kind.YOUTUBE
    assert material.youtube_id == VIDEO_ID
    assert material.subject == subject and material.created_by == teacher
    assert material.title == "Huella"
    assert material.published_at is None and material.storage_key is None
    assert not settings.PRIVATE_MEDIA_ROOT.exists()


@pytest.mark.parametrize(
    ("kind", "name", "payload", "mime"),
    [
        (Material.Kind.DOCUMENT, "lecture.pdf", PDF, "application/pdf"),
        (Material.Kind.VIDEO, "lecture.mp4", video_bytes(), "video/mp4"),
    ],
)
def test_creation_of_own_files_records_verified_private_metadata(
    context, kind, name, payload, mime
):
    from apps.materials.services import create_file_material

    teacher, _, subject = context
    upload = SimpleUploadedFile(name, payload, content_type="text/plain")
    material = create_file_material(
        teacher, subject_id=subject.pk, title="Lecture", kind=kind, upload=upload
    )
    material.refresh_from_db()
    assert material.created_by == teacher and material.subject == subject
    assert material.kind == kind and material.published_at is None
    assert material.storage_key.startswith("materials/")
    assert material.original_name == name and material.content_type == mime
    assert material.size_bytes == len(payload)
    assert material.sha256 == hashlib.sha256(payload).hexdigest()
    with storages["private"].open(material.storage_key) as stored:
        assert stored.read() == payload


def test_creation_rejects_unauthorized_and_invalid_inputs(context, settings):
    from apps.materials.services import create_file_material, create_youtube_material

    teacher, outsider, subject = context
    for actor, exception in ((outsider, PermissionDenied), (teacher, ValidationError)):
        with pytest.raises(exception):
            create_file_material(
                actor,
                subject_id=subject.pk,
                title="Invalid",
                kind=Material.Kind.DOCUMENT,
                upload=SimpleUploadedFile("bad.pdf", b"not a PDF"),
            )
        with pytest.raises(exception):
            create_youtube_material(
                actor, subject_id=subject.pk, title="Invalid", youtube="bad"
            )
    assert not Material.objects.exists()
    assert not settings.PRIVATE_MEDIA_ROOT.exists()


def test_mysql_constraint_error_removes_the_written_file(context, monkeypatch):
    from apps.materials.services import create_file_material

    teacher, _, subject = context
    original_save = Material.save
    written_keys = []

    def save_with_bad_metadata(material, *args, **kwargs):
        written_keys.append(material.storage_key)
        assert storages["private"].exists(material.storage_key)
        material.original_name = None
        return original_save(material, *args, **kwargs)

    monkeypatch.setattr(Material, "save", save_with_bad_metadata)
    with pytest.raises(IntegrityError, match="materials_valid_variant"):
        create_file_material(
            teacher,
            subject_id=subject.pk,
            title="Invalid",
            kind=Material.Kind.DOCUMENT,
            upload=SimpleUploadedFile("guide.pdf", PDF),
        )
    assert len(written_keys) == 1
    assert not storages["private"].exists(written_keys[0])
    assert not Material.objects.exists()


def test_file_creation_does_not_leave_a_file_on_an_outer_rollback(context, settings):
    from apps.materials.services import create_file_material

    teacher, _, subject = context
    with transaction.atomic(), pytest.raises(RuntimeError, match="durable"):
        create_file_material(
            teacher,
            subject_id=subject.pk,
            title="Draft",
            kind=Material.Kind.DOCUMENT,
            upload=SimpleUploadedFile("guide.pdf", PDF),
        )
    assert not Material.objects.exists()
    assert not settings.PRIVATE_MEDIA_ROOT.exists()
