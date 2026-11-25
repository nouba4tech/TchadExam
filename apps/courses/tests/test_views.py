import pytest
from django.urls import reverse

from apps.accounts.models import User
from apps.courses.models import Course, CourseCategory


@pytest.mark.django_db
def test_course_catalog_shows_only_published_courses(client):
    instructor = User.objects.create_user(
        username="trainer", email="trainer@example.com", password="test-password"
    )
    category = CourseCategory.objects.create(name="Sciences", slug="sciences")
    Course.objects.create(
        title="Cours publié",
        slug="cours-publie",
        category=category,
        instructor=instructor,
        summary="Une formation publiée.",
        description="Contenu du cours",
        status=Course.Status.PUBLISHED,
    )
    Course.objects.create(
        title="Cours brouillon",
        slug="cours-brouillon",
        category=category,
        instructor=instructor,
        summary="Une formation en préparation.",
        description="Contenu du cours",
    )

    response = client.get(reverse("courses:list"))

    assert response.status_code == 200
    assert b"Cours publi" in response.content
    assert b"Cours brouillon" not in response.content
