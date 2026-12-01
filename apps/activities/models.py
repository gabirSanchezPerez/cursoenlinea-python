from django.conf import settings
from django.db import models


class Activity(models.Model):
    subject = models.ForeignKey(
        "courses.Subject", on_delete=models.PROTECT, related_name="activities"
    )
    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        related_name="created_activities",
    )
    title = models.CharField(max_length=200)
    instructions = models.TextField()
    due_at = models.DateTimeField()
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    published_at = models.DateTimeField(blank=True, null=True)

    class Meta:
        indexes = [
            models.Index(
                fields=["subject", "published_at", "id"], name="activities_catalog_idx"
            ),
            models.Index(
                fields=["subject", "due_at", "id"], name="activities_subject_due_idx"
            ),
        ]
