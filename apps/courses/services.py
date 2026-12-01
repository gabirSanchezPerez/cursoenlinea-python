from django.core.exceptions import PermissionDenied
from django.db import transaction
from django.utils import timezone

from apps.accounts.models import User

from .models import Subject, TeachingAssignment
from .permissions import can_assign_teacher, can_create_subject, can_manage_subject


def create_subject(actor, *, title, description=""):
    if not can_create_subject(actor):
        raise PermissionDenied
    subject = Subject(title=title.strip(), description=description, created_by=actor)
    subject.full_clean()
    subject.save()
    return subject


@transaction.atomic
def assign_teacher(actor, *, subject_id, teacher_id):
    if not can_create_subject(actor):
        raise PermissionDenied
    subject = Subject.objects.select_for_update().get(pk=subject_id)
    teacher = User.objects.select_for_update().get(pk=teacher_id)
    if not can_assign_teacher(actor, subject, teacher):
        raise PermissionDenied
    assignment, created = TeachingAssignment.objects.get_or_create(
        subject=subject, teacher=teacher, defaults={"assigned_by": actor}
    )
    if not created and assignment.revoked_at is not None:
        assignment.revoked_at = None
        assignment.assigned_at = timezone.now()
        assignment.assigned_by = actor
        assignment.save(update_fields=["revoked_at", "assigned_at", "assigned_by"])
    return assignment


def publish_draft(resource):
    if resource.published_at is None:
        resource.published_at = timezone.now()
        resource.save(update_fields=["published_at", "updated_at"])
    return resource


@transaction.atomic
def publish_subject(actor, *, subject_id):
    subject = Subject.objects.select_for_update().get(pk=subject_id)
    if not can_manage_subject(actor, subject):
        raise PermissionDenied
    return publish_draft(subject)
