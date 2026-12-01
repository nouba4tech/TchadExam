import pytest
from django.contrib.auth import get_user_model
from django.core.management import call_command
from django.urls import reverse

from apps.courses.models import Course, Lesson


@pytest.mark.django_db
def test_seed_formations_is_idempotent_and_keeps_lessons(client):
    get_user_model().objects.create_superuser("admin", "admin@example.com", "x" * 12)
    call_command("seed_formations")
    lesson_ids = set(Lesson.objects.values_list("id", flat=True))
    call_command("seed_formations")

    assert Course.objects.filter(status=Course.Status.PUBLISHED).count() == 10
    assert set(Lesson.objects.values_list("id", flat=True)) == lesson_ids  # mise à jour en place
    assert Lesson.objects.filter(is_preview=True).count() == 10

    course = Course.objects.get(slug="maitriser-claude")
    assert course.external_url.startswith("https://")
    response = client.get(reverse("courses:detail", kwargs={"slug": course.slug}))
    assert response.status_code == 200
    assert course.external_url in response.content.decode()
    listing = client.get(reverse("courses:list")).content.decode()
    assert "/static/img/formations/maitriser-claude.png" in listing
