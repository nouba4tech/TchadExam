import pytest
from django.urls import reverse

from apps.catalog.models import Level


@pytest.mark.django_db
@pytest.mark.parametrize(
    ("language", "label", "direction"),
    [
        ("en", b"Explore past papers", b'lang="en" dir="ltr"'),
        ("ar", "الامتحانات".encode(), b'lang="ar" dir="rtl"'),
    ],
)
def test_language_switch_updates_site_language(client, language, label, direction):
    switch = client.post(
        reverse("set_language"),
        {"language": language, "next": "/"},
        HTTP_HOST="localhost",
    )
    response = client.get("/", HTTP_HOST="localhost")

    assert switch.status_code == 302
    assert response.status_code == 200
    assert label in response.content
    assert direction in response.content


@pytest.mark.django_db
def test_level_labels_follow_active_language():
    level = Level.objects.create(
        name="Première",
        name_en="First year of upper secondary",
        name_ar="السنة الأولى من المرحلة الثانوية",
        order=1,
    )

    from django.utils.translation import override

    with override("en"):
        assert str(level) == "First year of upper secondary"
    with override("ar"):
        assert str(level) == "السنة الأولى من المرحلة الثانوية"
