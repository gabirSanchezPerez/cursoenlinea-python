import re

import pytest
from django.core.exceptions import ImproperlyConfigured
from django.core.files.base import ContentFile
from django.core.files.storage import storages


def configure_roots(settings, root):
    settings.PRIVATE_MEDIA_ROOT = root / "private"
    settings.FILE_UPLOAD_TEMP_DIR = root / "uploads"
    settings.STATIC_ROOT = root / "collected-static"
    settings.STATICFILES_DIRS = [root / "static-source"]
    settings.STORAGES = settings.STORAGES.copy()


@pytest.mark.parametrize("domain", ("materials", "submissions"))
def test_private_storage_round_trip_without_public_url(settings, tmp_path, domain):
    configure_roots(settings, tmp_path)
    from apps.materials.storage import new_private_key

    key = new_private_key(domain)
    assert re.fullmatch(rf"{domain}/[a-f0-9]{{32}}", key)
    assert key != new_private_key(domain)

    storage = storages["private"]
    payload = b"private storage fixture"
    assert storage.save(key, ContentFile(payload)) == key
    assert storage.size(key) == len(payload)
    with storage.open(key, "rb") as stored:
        assert stored.read() == payload
    assert (tmp_path / "private" / key).is_file()
    with pytest.raises(NotImplementedError):
        storage.url(key)
    storage.delete(key)
    assert not storage.exists(key)


@pytest.mark.parametrize(
    ("private_path", "upload_path"),
    (("static-source/media", "uploads"), ("private", "collected-static/tmp")),
)
def test_private_roots_cannot_overlap_static_roots(
    settings, tmp_path, private_path, upload_path
):
    configure_roots(settings, tmp_path)
    settings.PRIVATE_MEDIA_ROOT = tmp_path / private_path
    settings.FILE_UPLOAD_TEMP_DIR = tmp_path / upload_path
    with pytest.raises(ImproperlyConfigured, match="static"):
        storages["private"]


def test_private_storage_has_separate_defaults_for_files_and_uploads(settings):
    private = settings.PRIVATE_MEDIA_ROOT.resolve()
    uploads = settings.FILE_UPLOAD_TEMP_DIR.resolve()
    assert private != uploads
    assert private not in uploads.parents
    assert uploads not in private.parents
