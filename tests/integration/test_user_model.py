import pytest
from django.conf import settings
from django.contrib.auth import get_user_model
from django.contrib.auth.hashers import identify_hasher
from django.db import IntegrityError, connection, migrations, transaction
from django.db.migrations.loader import MigrationLoader

PASSWORD = "fixture-only-password"
ROLES = ("ADMIN", "TEACHER", "STUDENT")


def test_initial_migration_declares_the_custom_user_and_argon2():
    assert settings.AUTH_USER_MODEL == "accounts.User"
    assert settings.PASSWORD_HASHERS[0].endswith(".Argon2PasswordHasher")

    loader = MigrationLoader(None)
    key = ("accounts", "0001_initial")
    migration = loader.disk_migrations[key]
    assert any(
        isinstance(operation, migrations.CreateModel) and operation.name == "User"
        for operation in migration.operations
    )
    assert migration.initial


@pytest.fixture
def user_model(request):
    assert settings.AUTH_USER_MODEL == "accounts.User"
    request.getfixturevalue("db")
    assert connection.vendor == "mysql"
    return get_user_model()


@pytest.mark.parametrize("role", ROLES)
def test_roles_are_persisted_and_passwords_use_argon2(user_model, role):
    user = user_model.objects.create_user(
        username=role.lower(), password=PASSWORD, role=role
    )
    user.refresh_from_db()
    assert user.role == role
    assert identify_hasher(user.password).algorithm == "argon2"
    assert user.check_password(PASSWORD)


def test_superuser_starts_with_admin_role(user_model):
    admin = user_model.objects.create_superuser(username="bootstrap", password=PASSWORD)
    assert (admin.role, admin.is_staff, admin.is_superuser) == ("ADMIN", True, True)
    with pytest.raises(ValueError, match="ADMIN"):
        user_model.objects.create_superuser(
            username="teacher-superuser", password=PASSWORD, role="TEACHER"
        )


def test_mysql_rejects_unrecognized_roles_and_duplicate_usernames(user_model):
    user_model.objects.create(username="unique", role="STUDENT")
    for username, role in (
        ("bad-role", "UNKNOWN"),
        ("lowercase-role", "admin"),
        ("missing-role", ""),
        ("unique", "ADMIN"),
    ):
        with pytest.raises(IntegrityError), transaction.atomic():
            user_model.objects.create(username=username, role=role)

    with connection.cursor() as cursor:
        constraints = connection.introspection.get_constraints(
            cursor, user_model._meta.db_table
        )
    assert any(
        index["index"] and index["columns"] == ["role", "is_active", "id"]
        for index in constraints.values()
    )
