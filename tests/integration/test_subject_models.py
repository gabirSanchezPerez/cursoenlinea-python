import pytest
from django.apps import apps
from django.contrib.auth import get_user_model
from django.db import IntegrityError, connection, transaction
from django.db.models import ProtectedError
from django.utils import timezone


@pytest.fixture
def course_models(request, django_db_blocker):
    assert connection.vendor == "mysql"
    with django_db_blocker.unblock(), connection.cursor() as cursor:
        cursor.execute("SELECT 1")
        assert cursor.fetchone() == (1,)
    subject = apps.get_model("courses", "Subject")
    assignment = apps.get_model("courses", "TeachingAssignment")
    request.getfixturevalue("db")
    return subject, assignment


@pytest.fixture
def course_records(course_models):
    Subject, TeachingAssignment = course_models
    users = get_user_model().objects
    admin = users.create(username="course-admin", role="ADMIN")
    teacher = users.create(username="course-teacher", role="TEACHER")
    subject = Subject.objects.create(title="Álgebra", created_by=admin)
    assignment = TeachingAssignment.objects.create(
        subject=subject, teacher=teacher, assigned_by=admin
    )
    return subject, assignment


def test_subject_defaults_and_teaching_assignment_fields(course_records):
    subject, assignment = course_records
    subject.refresh_from_db()
    assignment.refresh_from_db()

    assert subject.title == "Álgebra"
    assert subject._meta.get_field("title").max_length == 200
    assert subject.description == ""
    assert timezone.is_aware(subject.created_at)
    assert subject.updated_at >= subject.created_at
    assert subject.published_at is None
    assert subject.deleted_at is None
    assert assignment.subject_id == subject.pk
    assert assignment.teacher.role == "TEACHER"
    assert assignment.assigned_by_id == subject.created_by_id
    assert timezone.is_aware(assignment.assigned_at)
    assert assignment.revoked_at is None


def test_assignment_remains_unique_after_revocation(course_records):
    subject, assignment = course_records
    assignment.revoked_at = timezone.now()
    assignment.save(update_fields=["revoked_at"])

    with pytest.raises(IntegrityError), transaction.atomic():
        type(assignment).objects.create(
            subject=subject,
            teacher=assignment.teacher,
            assigned_by=assignment.assigned_by,
        )


def test_logically_deleted_subject_preserves_assignment(course_records):
    subject, assignment = course_records
    subject.deleted_at = timezone.now()
    subject.save(update_fields=["deleted_at"])
    assignment.refresh_from_db()
    assert assignment.subject_id == subject.pk
    assert assignment.subject.deleted_at == subject.deleted_at
    with pytest.raises(ProtectedError):
        subject.delete()
    for user in (assignment.teacher, assignment.assigned_by):
        with pytest.raises(ProtectedError):
            user.delete()


def test_mysql_has_catalog_and_teacher_indexes(course_models):
    Subject, TeachingAssignment = course_models
    with connection.cursor() as cursor:
        for model, columns in (
            (Subject, ["deleted_at", "published_at", "id"]),
            (TeachingAssignment, ["teacher_id", "revoked_at", "subject_id"]),
        ):
            indexes = connection.introspection.get_constraints(
                cursor, model._meta.db_table
            )
            assert any(
                entry["index"] and entry["columns"] == columns
                for entry in indexes.values()
            )
