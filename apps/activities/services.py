from django.core.exceptions import PermissionDenied
from django.db import transaction

from apps.courses.models import Subject
from apps.courses.services import publish_draft

from .models import Activity
from .permissions import can_manage_activities


@transaction.atomic
def create_activity(actor, *, subject_id, title, instructions, due_at):
    subject = Subject.objects.select_for_update().get(pk=subject_id)
    if not can_manage_activities(actor, subject):
        raise PermissionDenied
    activity = Activity(
        subject=subject,
        created_by=actor,
        title=title.strip(),
        instructions=instructions,
        due_at=due_at,
    )
    activity.full_clean()
    activity.save()
    return activity


@transaction.atomic
def publish_activity(actor, *, activity_id):
    subject_id = Activity.objects.values_list("subject_id", flat=True).get(
        pk=activity_id
    )
    subject = Subject.objects.select_for_update().get(pk=subject_id)
    if not can_manage_activities(actor, subject):
        raise PermissionDenied
    activity = Activity.objects.select_for_update().get(pk=activity_id, subject=subject)
    return publish_draft(activity)
