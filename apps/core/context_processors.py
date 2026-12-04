from django.conf import settings
from django.utils.functional import SimpleLazyObject
from django.utils.translation import get_language


def site_context(request):
    language_code = (get_language() or settings.LANGUAGE_CODE).split("-")[0]
    return {
        "SITE_NAME": settings.SITE_NAME,
        "LANGUAGES": settings.LANGUAGES,
        "LANGUAGE_CODE": language_code,
        "CORRECTION_PRICE": settings.CORRECTION_PRICE,
        "has_premium_access": SimpleLazyObject(lambda: _premium(request)),
    }


def _premium(request):
    from apps.payments.access import has_premium_access

    return has_premium_access(request.user) if hasattr(request, "user") else False
