from datetime import timedelta

import pytest
from django.apps import apps
from django.contrib.auth import get_user_model
from django.db import IntegrityError, connection, transaction
from django.db.models import ProtectedError
from django.utils import timezone


@pytest.fixture
def activity_model(request, django_db_blocker):
    assert connection.vendor == "mysql"
    with django_db_blocker.unblock(), connection.cursor() as cursor:
        cursor.execute("SELECT 1")
        assert cursor.fetchone() == (1,)
    model = apps.get_model("activities", "Activity")
    request.getfixturevalue("db")
    return model


@pytest.fixture
def fields(activity_model):
    users = get_user_model().objects
    admin = users.create(username="activity-admin", role="ADMIN")
    teacher = users.create(username="activity-teacher", role="TEACHER")
    subject = apps.get_model("courses", "Subject").objects.create(
        title="Historia", created_by=admin
    )
    return {
        "subject": subject,
        "created_by": teacher,
        "title": "Reseña",
        "instructions": "Entrega tu reseña de la primera lectura.",
    }


def test_deadline_is_required_in_mysql(activity_model, fields):
    with pytest.raises(IntegrityError), transaction.atomic():
        activity_model.objects.create(**fields, due_at=None)


def test_activity_persists_deadline_and_publishes_independently(activity_model, fields):
    due_at = timezone.now() + timedelta(days=7)
    activity = activity_model.objects.create(**fields, due_at=due_at)
    activity.refresh_from_db()

    assert activity.title == "Reseña"
    assert activity._meta.get_field("title").max_length == 200
    assert activity.instructions == fields["instructions"]
    assert activity.created_by_id == fields["created_by"].pk
    assert activity.subject_id == fields["subject"].pk
    assert activity.due_at == due_at and timezone.is_aware(activity.due_at)
    assert timezone.is_aware(activity.created_at)
    assert activity.updated_at >= activity.created_at
    assert activity.published_at is None

    activity.published_at = timezone.now()
    activity.save(update_fields=["published_at"])
    activity.refresh_from_db()
    assert activity.published_at is not None
    assert activity.subject.published_at is None


def test_activity_indexes_and_protected_relations(activity_model, fields):
    activity_model.objects.create(**fields, due_at=timezone.now())
    with connection.cursor() as cursor:
        constraints = connection.introspection.get_constraints(
            cursor, activity_model._meta.db_table
        )
    indexes = {
        tuple(entry["columns"]) for entry in constraints.values() if entry["index"]
    }
    assert ("subject_id", "published_at", "id") in indexes
    assert ("subject_id", "due_at", "id") in indexes
    for referenced in (fields["subject"], fields["created_by"]):
        with pytest.raises(ProtectedError):
            referenced.delete()
