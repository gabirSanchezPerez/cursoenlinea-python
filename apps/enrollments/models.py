from django.conf import settings
from django.db import models
from django.utils import timezone


class Enrollment(models.Model):
    subject = models.ForeignKey(
        "courses.Subject", on_delete=models.PROTECT, related_name="enrollments"
    )
    student = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.PROTECT, related_name="enrollments"
    )
    granted_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        related_name="granted_enrollments",
    )
    granted_at = models.DateTimeField(default=timezone.now)
    revoked_at = models.DateTimeField(blank=True, null=True)
    revoked_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        related_name="revoked_enrollments",
        blank=True,
        null=True,
    )

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=["subject", "student"], name="enrollments_subject_student_uniq"
            ),
            models.CheckConstraint(
                condition=(
                    models.Q(revoked_at__isnull=True, revoked_by__isnull=True)
                    | models.Q(revoked_at__isnull=False, revoked_by__isnull=False)
                ),
                name="enrollments_revocation_pair",
            ),
        ]
        indexes = [
            models.Index(
                fields=["student", "revoked_at", "subject"],
                name="enrollments_student_active_idx",
            ),
        ]
