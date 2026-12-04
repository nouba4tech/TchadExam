from django.conf import settings
from django.utils.module_loading import import_string

from .base import PaymentError, PaymentProvider, PaymentStatus

__all__ = ["PaymentError", "PaymentProvider", "PaymentStatus", "get_provider"]


def get_provider():
    return import_string(settings.PAYMENT_PROVIDER)()
