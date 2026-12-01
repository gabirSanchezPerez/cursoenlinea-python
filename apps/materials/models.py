from django.conf import settings
from django.db import models
from django.db.models.functions import Length
from django.db.models.lookups import Exact, GreaterThan
from django.utils.translation import gettext_lazy as _

_YOUTUBE_VARIANT = models.Q(
    kind="YOUTUBE",
    youtube_id__isnull=False,
    storage_key__isnull=True,
    original_name__isnull=True,
    content_type__isnull=True,
    size_bytes__isnull=True,
    sha256__isnull=True,
) & models.Q(Exact(Length("youtube_id"), 11))

_FILE_VARIANT = (
    models.Q(
        youtube_id__isnull=True,
        storage_key__isnull=False,
        original_name__isnull=False,
        content_type__isnull=False,
        size_bytes__isnull=False,
        sha256__isnull=False,
    )
    & models.Q(
        GreaterThan(Length("storage_key"), 0),
        GreaterThan(Length("original_name"), 0),
        GreaterThan(Length("content_type"), 0),
        Exact(Length("sha256"), 64),
    )
    & (
        models.Q(kind="VIDEO", size_bytes__range=(1, 200_000_000))
        | models.Q(kind="DOCUMENT", size_bytes__range=(1, 20_000_000))
    )
)


class Material(models.Model):
    class Kind(models.TextChoices):
        VIDEO = "VIDEO", _("Video propio")
        YOUTUBE = "YOUTUBE", _("Video de YouTube")
        DOCUMENT = "DOCUMENT", _("Documento")

    subject = models.ForeignKey(
        "courses.Subject", on_delete=models.PROTECT, related_name="materials"
    )
    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        related_name="created_materials",
    )
    title = models.CharField(max_length=200)
    kind = models.CharField(
        max_length=8, choices=Kind.choices, db_collation="utf8mb4_bin"
    )
    youtube_id = models.CharField(
        max_length=11, db_collation="utf8mb4_bin", blank=True, null=True
    )
    storage_key = models.CharField(
        max_length=255, unique=True, db_collation="utf8mb4_bin", blank=True, null=True
    )
    original_name = models.CharField(max_length=255, blank=True, null=True)
    content_type = models.CharField(max_length=127, blank=True, null=True)
    size_bytes = models.PositiveIntegerField(blank=True, null=True)
    sha256 = models.CharField(max_length=64, blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    published_at = models.DateTimeField(blank=True, null=True)

    class Meta:
        constraints = [
            models.CheckConstraint(
                condition=_YOUTUBE_VARIANT | _FILE_VARIANT,
                name="materials_valid_variant",
            ),
        ]
        indexes = [
            models.Index(
                fields=["subject", "published_at", "id"], name="materials_catalog_idx"
            ),
        ]
