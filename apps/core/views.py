from django.conf import settings
from django.http import HttpResponse
from django.shortcuts import render
from django.urls import reverse
from django.views.decorators.http import require_GET


@require_GET
def robots_txt(request):
    lines = [
        "User-agent: *",
        "Disallow: /admin/",
        "Disallow: /comptes/",
        "Disallow: /apprendre/",
        "Disallow: /abonnements/notification/",
        "Disallow: /abonnements/retour/",
        "Disallow: /i18n/",
        f"Sitemap: {request.build_absolute_uri(reverse('sitemap'))}",
    ]
    return HttpResponse("\n".join(lines) + "\n", content_type="text/plain")


def _legal_context():
    return {
        "publisher": settings.LEGAL_PUBLISHER,
        "contact_email": settings.CONTACT_EMAIL,
        "hosting": "Vercel Inc., 440 N Barranca Ave #4133, Covina, CA 91723, États-Unis",
    }


def legal(request):
    return render(request, "core/legal.html", _legal_context())


def terms(request):
    return render(request, "core/terms.html", _legal_context())


def privacy(request):
    return render(request, "core/privacy.html", _legal_context())
