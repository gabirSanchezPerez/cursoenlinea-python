import hashlib

from django.core.exceptions import PermissionDenied, ValidationError
from django.core.files.storage import storages
from django.db import transaction
from django.utils.translation import gettext_lazy as _

from apps.courses.models import Subject
from apps.courses.services import publish_draft

from .models import Material
from .permissions import can_manage_materials
from .storage import new_private_key
from .validators import validate_upload
from .youtube import normalize_youtube_id

_FILE_CATEGORIES = {Material.Kind.DOCUMENT: "document", Material.Kind.VIDEO: "video"}


@transaction.atomic
def publish_material(actor, *, material_id):
    subject_id = Material.objects.values_list("subject_id", flat=True).get(
        pk=material_id
    )
    subject = _managed_subject(actor, subject_id, lock=True)
    material = Material.objects.select_for_update().get(pk=material_id, subject=subject)
    return publish_draft(material)


@transaction.atomic
def create_youtube_material(actor, *, subject_id, title, youtube):
    subject = _managed_subject(actor, subject_id, lock=True)
    material = Material(
        subject=subject,
        created_by=actor,
        title=title.strip(),
        kind=Material.Kind.YOUTUBE,
        youtube_id=normalize_youtube_id(youtube),
    )
    material.full_clean(validate_unique=False, validate_constraints=False)
    material.save()
    return material


def create_file_material(actor, *, subject_id, title, kind, upload):
    """Own the outer transaction so a failed insert cannot leave a committed file."""
    _managed_subject(actor, subject_id)
    if kind not in _FILE_CATEGORIES:
        raise ValidationError(_("El tipo de material no admite un archivo propio."))
    content_type = validate_upload(upload, _FILE_CATEGORIES[kind])
    digest = hashlib.sha256()
    size = 0
    for chunk in upload.chunks():
        digest.update(chunk)
        size += len(chunk)
    upload.seek(0)

    storage = storages["private"]
    written_key = None
    try:
        with transaction.atomic(durable=True):
            subject = _managed_subject(actor, subject_id, lock=True)
            material = Material(
                subject=subject,
                created_by=actor,
                title=title.strip(),
                kind=kind,
                storage_key=new_private_key("materials"),
                original_name=upload.name,
                content_type=content_type,
                size_bytes=size,
                sha256=digest.hexdigest(),
            )
            material.full_clean(validate_unique=False, validate_constraints=False)
            written_key = storage.save(material.storage_key, upload, max_length=255)
            material.storage_key = written_key
            material.save()
    except Exception:
        if written_key is not None:
            storage.delete(written_key)
        raise
    return material


def _managed_subject(actor, subject_id, *, lock=False):
    queryset = Subject.objects.select_for_update() if lock else Subject.objects
    subject = queryset.get(pk=subject_id)
    if not can_manage_materials(actor, subject):
        raise PermissionDenied
    return subject
