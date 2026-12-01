from datetime import timedelta

import pytest
from django.core.exceptions import PermissionDenied, ValidationError
from django.db import connection
from django.utils import timezone

from apps.accounts.models import User
from apps.courses.models import Subject, TeachingAssignment
from apps.materials.models import Material

pytestmark = pytest.mark.django_db


@pytest.fixture
def actors():
    assert connection.vendor == "mysql"
    return (
        User.objects.create(username="admin", role="ADMIN"),
        User.objects.create(username="teacher", role="TEACHER"),
        User.objects.create(username="outsider", role="TEACHER"),
    )


def test_admin_creates_and_assigns_without_duplicate_rows(actors):
    from apps.courses.services import assign_teacher, create_subject

    admin, teacher, outsider = actors
    with pytest.raises(PermissionDenied):
        create_subject(outsider, title="Physical sciences")
    with pytest.raises(ValidationError):
        create_subject(admin, title=" ")
    subject = create_subject(admin, title="Física")
    assert subject.created_by == admin
    assert subject.published_at is None
    with pytest.raises(PermissionDenied):
        assign_teacher(outsider, subject_id=subject.pk, teacher_id=teacher.pk)
    assignment = assign_teacher(admin, subject_id=subject.pk, teacher_id=teacher.pk)
    assert assignment.assigned_by == admin
    assert (
        assign_teacher(admin, subject_id=subject.pk, teacher_id=teacher.pk)
        == assignment
    )
    assignment.revoked_at = timezone.now()
    assignment.save(update_fields=["revoked_at"])
    assert (
        assign_teacher(admin, subject_id=subject.pk, teacher_id=teacher.pk)
        == assignment
    )
    assignment.refresh_from_db()
    assert assignment.revoked_at is None
    assert TeachingAssignment.objects.count() == 1


def test_publication_changes_only_the_selected_resource(actors):
    from apps.activities.services import create_activity, publish_activity
    from apps.courses.services import assign_teacher, create_subject, publish_subject
    from apps.materials.services import publish_material

    admin, teacher, outsider = actors
    subject = create_subject(admin, title="Física")
    assign_teacher(admin, subject_id=subject.pk, teacher_id=teacher.pk)
    activity_fields = {
        "subject_id": subject.pk,
        "title": "Práctica",
        "instructions": "Resuelve los ejercicios.",
        "due_at": timezone.now() + timedelta(days=2),
    }
    with pytest.raises(PermissionDenied):
        create_activity(outsider, **activity_fields)
    with pytest.raises(ValidationError):
        create_activity(teacher, **{**activity_fields, "due_at": None})
    activity = create_activity(teacher, **activity_fields)
    material = Material.objects.create(
        subject=subject,
        created_by=teacher,
        title="Introducción",
        kind="YOUTUBE",
        youtube_id="AbCd1234_-Z",
    )

    for action, target_id, resource in (
        (publish_activity, {"activity_id": activity.pk}, activity),
        (publish_material, {"material_id": material.pk}, material),
        (publish_subject, {"subject_id": subject.pk}, subject),
    ):
        with pytest.raises(PermissionDenied):
            action(outsider, **target_id)
        resource.refresh_from_db()
        assert resource.published_at is None
        first = action(teacher, **target_id).published_at
        assert timezone.is_aware(first)
        assert action(teacher, **target_id).published_at == first
        if resource != subject:
            assert Subject.objects.get(pk=subject.pk).published_at is None
        if resource == activity:
            assert Material.objects.get(pk=material.pk).published_at is None
