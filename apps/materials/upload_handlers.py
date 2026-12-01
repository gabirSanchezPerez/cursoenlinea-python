from uuid import uuid4

from django.core.exceptions import ValidationError
from django.core.files.base import ContentFile
from django.core.files.uploadedfile import UploadedFile
from django.core.files.uploadhandler import FileUploadHandler, StopUpload
from django.utils.translation import gettext_lazy as _

from .storage import PrivateFileStorage
from .validators import UPLOAD_LIMITS, validate_upload


class _SpoolUpload(UploadedFile):
    def __init__(self, storage, key, name, content_type):
        super().__init__(storage.open(key, "w+b"), name=name, content_type=content_type)
        self.storage = storage
        self.key = key

    def close(self):
        if not self.closed:
            try:
                super().close()
            finally:
                self.storage.delete(self.key)


class PrivateUploadHandler(FileUploadHandler):
    """Use as the form's sole upload handler, and check error before consuming FILES."""

    def __init__(self, request=None, *, category):
        super().__init__(request)
        self.category = category
        self.limit = UPLOAD_LIMITS[category]
        self.error = None

    def new_file(
        self, field_name, file_name, content_type, content_length, *args, **kwargs
    ):
        if hasattr(self, "file"):
            self._reject(ValidationError(_("Solo se admite un archivo.")))
        super().new_file(
            field_name, file_name, content_type, content_length, *args, **kwargs
        )
        if content_length is not None and content_length > self.limit:
            self._reject(ValidationError(_("El archivo supera el tamaño permitido.")))
        storage = PrivateFileStorage(temporary=True)
        key = storage.save(uuid4().hex, ContentFile(b""))
        try:
            self.file = _SpoolUpload(storage, key, file_name, content_type)
        except Exception:
            storage.delete(key)
            raise

    def receive_data_chunk(self, raw_data, start):
        if start + len(raw_data) > self.limit:
            self._reject(ValidationError(_("El archivo supera el tamaño permitido.")))
        try:
            self.file.write(raw_data)
        except OSError:
            self.file.close()
            raise

    def file_complete(self, file_size):
        self.file.size = file_size
        try:
            self.file.content_type = validate_upload(self.file, self.category)
        except ValidationError as error:
            self._reject(error)
        except OSError:
            self.file.close()
            raise
        return self.file

    def upload_interrupted(self):
        if hasattr(self, "file"):
            self.file.close()

    def _reject(self, error):
        self.error = error
        self.upload_interrupted()
        raise StopUpload
