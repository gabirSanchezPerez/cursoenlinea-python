import pytest
from django.contrib.auth.models import AnonymousUser
from django.db import connection
from django.utils import timezone

from apps.accounts.models import User
from apps.courses.models import Subject, TeachingAssignment

pytestmark = pytest.mark.django_db


@pytest.fixture
def access():
    assert connection.vendor == "mysql"
    actors = {
        "admin": User.objects.create(username="admin", role="ADMIN"),
        "teacher": User.objects.create(username="teacher", role="TEACHER"),
        "student": User.objects.create(username="student", role="STUDENT"),
        "other": User.objects.create(username="other", role="TEACHER"),
        "inactive": User.objects.create(
            username="inactive", role="TEACHER", is_active=False
        ),
        "anonymous": AnonymousUser(),
    }
    subject = Subject.objects.create(title="Cálculo", created_by=actors["admin"])
    for name in ("teacher", "inactive", "admin", "student"):
        TeachingAssignment.objects.create(
            subject=subject, teacher=actors[name], assigned_by=actors["admin"]
        )
    return actors, subject


@pytest.mark.parametrize(
    "name", ("admin", "teacher", "student", "other", "inactive", "anonymous")
)
def test_permissions_respect_roles_even_if_an_assignment_exists(access, name):
    from apps.activities.permissions import can_manage_activities
    from apps.courses.permissions import (
        can_assign_teacher,
        can_create_subject,
        can_manage_subject,
    )
    from apps.materials.permissions import can_manage_materials

    actors, subject = access
    actor = actors[name]
    assert can_create_subject(actor) is (name == "admin")
    assert can_assign_teacher(actor, subject, actors["teacher"]) is (name == "admin")
    for policy in (can_manage_subject, can_manage_materials, can_manage_activities):
        assert policy(actor, subject) is (name == "teacher")


def test_revocation_and_archive_deny_management(access):
    from apps.courses.permissions import can_assign_teacher, can_manage_subject

    actors, subject = access
    teacher = actors["teacher"]
    assert can_manage_subject(teacher, subject)
    assert not can_assign_teacher(actors["admin"], subject, actors["inactive"])
    assert not can_assign_teacher(actors["admin"], subject, actors["student"])
    subject.teaching_assignments.filter(teacher=teacher).update(
        revoked_at=timezone.now()
    )
    assert not can_manage_subject(teacher, subject)

    subject.deleted_at = timezone.now()
    assert not can_assign_teacher(actors["admin"], subject, teacher)
    assert not can_manage_subject(teacher, subject)
