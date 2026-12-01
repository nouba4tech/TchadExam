from django.conf import settings
from django.utils.translation import get_language


def site_context(request):
    language_code = (get_language() or settings.LANGUAGE_CODE).split("-")[0]
    return {
        "SITE_NAME": settings.SITE_NAME,
        "LANGUAGES": settings.LANGUAGES,
        "LANGUAGE_CODE": language_code,
    }
