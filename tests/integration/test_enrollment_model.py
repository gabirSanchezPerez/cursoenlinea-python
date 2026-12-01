import pytest
from django.apps import apps
from django.contrib.auth import get_user_model
from django.db import IntegrityError, connection, transaction
from django.db.models import ProtectedError
from django.utils import timezone


@pytest.fixture
def enrollment_model(request, django_db_blocker):
    assert connection.vendor == "mysql"
    with django_db_blocker.unblock(), connection.cursor() as cursor:
        cursor.execute("SELECT 1")
        assert cursor.fetchone() == (1,)
    model = apps.get_model("enrollments", "Enrollment")
    request.getfixturevalue("db")
    return model


@pytest.fixture
def enrollment_records(enrollment_model):
    users = get_user_model().objects
    admin = users.create(username="enrollment-admin", role="ADMIN")
    student = users.create(username="enrollment-student", role="STUDENT")
    teacher = users.create(username="enrollment-teacher", role="TEACHER")
    revoker = users.create(username="enrollment-revoker", role="TEACHER")
    subject = apps.get_model("courses", "Subject").objects.create(
        title="Astronomía", created_by=admin
    )
    enrollment = enrollment_model.objects.create(
        subject=subject, student=student, granted_by=teacher
    )
    return enrollment, revoker


def test_grant_and_revocation_timestamps_persist_in_mysql(enrollment_records):
    enrollment, revoker = enrollment_records
    enrollment.refresh_from_db()
    assert timezone.is_aware(enrollment.granted_at)
    assert enrollment.student.role == "STUDENT"
    assert enrollment.granted_by.role == "TEACHER"
    assert enrollment.revoked_at is None
    assert enrollment.revoked_by_id is None

    revoked_at = timezone.now()
    enrollment.revoked_at = revoked_at
    enrollment.revoked_by = revoker
    enrollment.save(update_fields=["revoked_at", "revoked_by"])
    enrollment.refresh_from_db()
    assert enrollment.revoked_at == revoked_at
    assert enrollment.revoked_by_id == revoker.pk

    enrollment.revoked_at = None
    enrollment.revoked_by = None
    enrollment.save(update_fields=["revoked_at", "revoked_by"])
    enrollment.refresh_from_db()
    assert (enrollment.revoked_at, enrollment.revoked_by_id) == (None, None)


def test_mysql_requires_revocation_date_and_actor_together(enrollment_records):
    enrollment, revoker = enrollment_records
    rows = type(enrollment).objects.filter(pk=enrollment.pk)
    for invalid in (
        {"revoked_at": timezone.now()},
        {"revoked_by_id": revoker.pk},
    ):
        with pytest.raises(IntegrityError), transaction.atomic():
            rows.update(**invalid)


def test_subject_student_pair_remains_unique_when_revoked(enrollment_records):
    enrollment, revoker = enrollment_records
    enrollment.revoked_at = timezone.now()
    enrollment.revoked_by = revoker
    enrollment.save(update_fields=["revoked_at", "revoked_by"])
    with pytest.raises(IntegrityError), transaction.atomic():
        type(enrollment).objects.create(
            subject=enrollment.subject,
            student=enrollment.student,
            granted_by=enrollment.granted_by,
        )


def test_mysql_catalog_index_and_protected_relations(enrollment_records):
    enrollment, revoker = enrollment_records
    enrollment.revoked_at = timezone.now()
    enrollment.revoked_by = revoker
    enrollment.save(update_fields=["revoked_at", "revoked_by"])
    with connection.cursor() as cursor:
        indexes = connection.introspection.get_constraints(
            cursor, enrollment._meta.db_table
        )
    assert any(
        entry["index"]
        and entry["columns"] == ["student_id", "revoked_at", "subject_id"]
        for entry in indexes.values()
    )
    for referenced in (
        enrollment.subject,
        enrollment.student,
        enrollment.granted_by,
        revoker,
    ):
        with pytest.raises(ProtectedError):
            referenced.delete()
