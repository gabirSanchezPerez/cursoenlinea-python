import pytest
from django.contrib.auth import SESSION_KEY, get_user_model
from django.test import Client

LOGIN = "/cuenta/entrar/"
LOGOUT = "/cuenta/salir/"
PASSWORD = "fixture-only-password"

pytestmark = pytest.mark.django_db


@pytest.fixture
def account():
    return get_user_model().objects.create_user(
        username="tester", password=PASSWORD, role="STUDENT"
    )


@pytest.fixture
def browser_with_login_form():
    browser = Client(enforce_csrf_checks=True)
    response = browser.get(LOGIN)
    assert response.status_code == 200
    return browser, response


def submit_login(browser, account):
    return browser.post(
        LOGIN,
        {
            "username": account.username,
            "password": PASSWORD,
            "csrfmiddlewaretoken": browser.cookies["csrftoken"].value,
        },
    )


def test_login_form_has_accessible_labels_and_csrf(browser_with_login_form):
    browser, response = browser_with_login_form
    assert b'for="id_username"' in response.content
    assert b'for="id_password"' in response.content
    assert b'name="csrfmiddlewaretoken"' in response.content
    assert (
        browser.post(LOGIN, {"username": "tester", "password": PASSWORD}).status_code
        == 403
    )


def test_active_account_can_login_and_logout(browser_with_login_form, account):
    browser, _ = browser_with_login_form
    response = submit_login(browser, account)
    assert response.status_code == 302
    assert response.url == LOGIN
    assert browser.session[SESSION_KEY] == str(account.pk)
    assert browser.get(LOGIN).wsgi_request.user.pk == account.pk

    assert browser.get(LOGOUT).status_code == 405
    assert browser.post(LOGOUT).status_code == 403
    logout = browser.post(
        LOGOUT, {"csrfmiddlewaretoken": browser.cookies["csrftoken"].value}
    )
    assert logout.status_code == 302
    assert logout.url == LOGIN
    assert SESSION_KEY not in browser.session


def test_inactive_account_cannot_login(browser_with_login_form, account):
    browser, _ = browser_with_login_form
    account.is_active = False
    account.save(update_fields=["is_active"])
    response = submit_login(browser, account)
    assert response.status_code == 200
    assert response.context["form"].errors
    assert SESSION_KEY not in browser.session


def test_existing_session_is_rejected_after_account_deactivation(
    browser_with_login_form, account
):
    browser, _ = browser_with_login_form
    assert submit_login(browser, account).status_code == 302
    assert SESSION_KEY in browser.session

    account.is_active = False
    account.save(update_fields=["is_active"])
    response = browser.get(LOGIN)
    assert not response.wsgi_request.user.is_authenticated
    assert b'name="username"' in response.content
