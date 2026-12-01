from pathlib import Path
from uuid import uuid4

from django.conf import settings
from django.core.exceptions import ImproperlyConfigured
from django.core.files.storage import FileSystemStorage


def new_private_key(domain):
    if domain not in ("materials", "submissions"):
        raise ValueError("Unknown private storage domain.")
    return f"{domain}/{uuid4().hex}"


def _overlap(left, right):
    return left.is_relative_to(right) or right.is_relative_to(left)


class PrivateFileStorage(FileSystemStorage):
    def __init__(self, *, temporary=False):
        private = Path(settings.PRIVATE_MEDIA_ROOT).resolve()
        uploads = Path(settings.FILE_UPLOAD_TEMP_DIR).resolve()
        static_roots = [settings.STATIC_ROOT]
        static_roots.extend(
            entry[1] if isinstance(entry, (tuple, list)) else entry
            for entry in settings.STATICFILES_DIRS
        )
        for root in static_roots:
            if root:
                static = Path(root).resolve()
                if _overlap(private, static) or _overlap(uploads, static):
                    raise ImproperlyConfigured(
                        "Private media and upload directories must not overlap static directories."
                    )
        if _overlap(private, uploads):
            raise ImproperlyConfigured(
                "Private media and upload directories must be separate."
            )
        super().__init__(
            location=uploads if temporary else private,
            file_permissions_mode=0o600,
            directory_permissions_mode=0o700,
        )

    def url(self, name):
        raise NotImplementedError("Private files have no public URL.")
