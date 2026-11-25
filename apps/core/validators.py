from pathlib import Path

from django.core.exceptions import ValidationError
from django.utils.deconstruct import deconstructible


@deconstructible
class UploadValidator:
    def __init__(self, max_size_mb=20, allowed_extensions=(".pdf",)):
        self.max_size_mb = max_size_mb
        self.allowed_extensions = tuple(ext.lower() for ext in allowed_extensions)

    def __call__(self, upload):
        suffix = Path(upload.name).suffix.lower()
        if suffix not in self.allowed_extensions:
            raise ValidationError("Format de fichier non autorisé.")
        if upload.size > self.max_size_mb * 1024 * 1024:
            raise ValidationError(f"Le fichier ne doit pas dépasser {self.max_size_mb} Mo.")


def validate_upload(max_size_mb=20, allowed_extensions=None):
    extensions = tuple(allowed_extensions or (".pdf",))
    return UploadValidator(max_size_mb, extensions)
