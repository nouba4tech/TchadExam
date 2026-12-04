from django.contrib import admin
from django.urls import include, path
from django.conf import settings
from django.conf.urls.static import static
from django.contrib.sitemaps.views import sitemap
from django.views.i18n import set_language

from apps.core.sitemaps import SITEMAPS
from apps.core.views import robots_txt
from apps.dashboard.views import home

urlpatterns = [
    path("admin/", admin.site.urls),
    path("i18n/setlang/", set_language, name="set_language"),
    path("", home, name="home"),
    path("robots.txt", robots_txt, name="robots_txt"),
    path("sitemap.xml", sitemap, {"sitemaps": SITEMAPS}, name="sitemap"),
    path("", include("apps.core.urls")),
    path("comptes/", include("apps.accounts.urls")),
    path("examens/", include("apps.exams.urls")),
    path("concours/", include("apps.competitions.urls")),
    path("formations/", include("apps.courses.urls")),
    path("apprendre/", include("apps.learning.urls")),
    path("quiz/", include("apps.quizzes.urls")),
    path("abonnements/", include("apps.payments.urls")),
    path("communaute/", include("apps.community.urls")),
    path("api/v1/", include("apps.api.v1.urls")),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
