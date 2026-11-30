import pytest
from django.contrib.auth.models import AnonymousUser

from apps.accounts.models import User


@pytest.mark.parametrize("role", User.Role.values)
@pytest.mark.parametrize("active", (True, False))
def test_role_requires_an_active_account(role, active):
    from apps.accounts.permissions import has_role, is_active_account

    actor = User(role=role, is_active=active, is_staff=True, is_superuser=True)
    assert is_active_account(actor) is active
    for expected_role in User.Role:
        assert has_role(actor, expected_role) is (active and role == expected_role)


@pytest.mark.parametrize("actor", (None, AnonymousUser()))
def test_absent_and_anonymous_accounts_have_no_permissions(actor):
    from apps.accounts.permissions import has_role, is_active_account

    assert not is_active_account(actor)
    assert not has_role(actor, User.Role.ADMIN)
