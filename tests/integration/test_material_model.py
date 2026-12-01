import pytest
from django.apps import apps
from django.contrib.auth import get_user_model
from django.db import IntegrityError, connection, transaction
from django.db.models import ProtectedError
from django.utils import timezone


@pytest.fixture
def material_model(request, django_db_blocker):
    assert connection.vendor == "mysql"
    with django_db_blocker.unblock(), connection.cursor() as cursor:
        cursor.execute("SELECT 1")
        assert cursor.fetchone() == (1,)
    model = apps.get_model("materials", "Material")
    request.getfixturevalue("db")
    return model


@pytest.fixture
def base_fields(material_model):
    users = get_user_model().objects
    admin = users.create(username="material-admin", role="ADMIN")
    teacher = users.create(username="material-teacher", role="TEACHER")
    subject = apps.get_model("courses", "Subject").objects.create(
        title="Óptica", created_by=admin
    )
    return {"subject": subject, "created_by": teacher, "title": "Introducción"}


def file_fields(kind):
    if kind == "VIDEO":
        return {
            "kind": kind,
            "storage_key": "materials/Video",
            "original_name": "video.mp4",
            "content_type": "video/mp4",
            "size_bytes": 200_000_000,
            "sha256": "a" * 64,
        }
    return {
        "kind": kind,
        "storage_key": "materials/Document",
        "original_name": "documento.pdf",
        "content_type": "application/pdf",
        "size_bytes": 20_000_000,
        "sha256": "b" * 64,
    }


def test_valid_material_variants_and_independent_publication(
    material_model, base_fields
):
    youtube = material_model.objects.create(
        **base_fields, kind="YOUTUBE", youtube_id="AbCd1234_-Z"
    )
    video = material_model.objects.create(**base_fields, **file_fields("VIDEO"))
    document = material_model.objects.create(**base_fields, **file_fields("DOCUMENT"))
    assert youtube.storage_key is None and youtube.size_bytes is None
    assert video.youtube_id is None and video.size_bytes == 200_000_000
    assert document.youtube_id is None and document.size_bytes == 20_000_000
    assert youtube.published_at is None
    assert timezone.is_aware(youtube.created_at)
    assert youtube.updated_at >= youtube.created_at

    youtube.published_at = timezone.now()
    youtube.save(update_fields=["published_at"])
    youtube.refresh_from_db()
    assert youtube.published_at is not None
    assert youtube.subject.published_at is None


def test_mysql_rejects_invalid_variant_combinations_and_sizes(
    material_model, base_fields
):
    video = file_fields("VIDEO")
    document = file_fields("DOCUMENT")
    for invalid in (
        {"kind": "OTHER"},
        {"kind": "youtube", "youtube_id": "AbCd1234_-Z"},
        {"kind": "YOUTUBE", "youtube_id": None},
        {"kind": "YOUTUBE", "youtube_id": "short"},
        {"kind": "YOUTUBE", "youtube_id": "AbCd1234_-Z", "size_bytes": 10},
        {**video, "youtube_id": "AbCd1234_-Z"},
        {**video, "size_bytes": 200_000_001},
        {**video, "size_bytes": None},
        {**document, "size_bytes": 20_000_001},
        {**document, "size_bytes": 0},
        {**document, "original_name": None},
        {**document, "storage_key": ""},
        {**document, "sha256": "a"},
    ):
        with pytest.raises(IntegrityError), transaction.atomic():
            material_model.objects.create(**base_fields, **invalid)


def test_storage_keys_are_unique_and_private_identifiers_compare_exactly(
    material_model, base_fields
):
    video = file_fields("VIDEO")
    material_model.objects.create(**base_fields, **video)
    with pytest.raises(IntegrityError), transaction.atomic():
        material_model.objects.create(**base_fields, **video)
    material_model.objects.create(
        **base_fields, **{**video, "storage_key": "materials/video"}
    )
    assert material_model.objects.filter(storage_key=video["storage_key"]).count() == 1
    material_model.objects.create(
        **base_fields, kind="YOUTUBE", youtube_id="AbCd1234_-Z"
    )
    assert not material_model.objects.filter(youtube_id="abcd1234_-z").exists()


def test_mysql_catalog_index_and_protected_relations(material_model, base_fields):
    material_model.objects.create(
        **base_fields, kind="YOUTUBE", youtube_id="AbCd1234_-Z"
    )
    with connection.cursor() as cursor:
        indexes = connection.introspection.get_constraints(
            cursor, material_model._meta.db_table
        )
    assert any(
        entry["index"] and entry["columns"] == ["subject_id", "published_at", "id"]
        for entry in indexes.values()
    )
    for referenced in (base_fields["subject"], base_fields["created_by"]):
        with pytest.raises(ProtectedError):
            referenced.delete()
