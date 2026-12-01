import pytest
from django.core.files.uploadedfile import SimpleUploadedFile
from django.urls import reverse

from apps.accounts.models import User
from apps.courses.models import Course, CourseCategory, Lesson, Module
from apps.learning.models import Enrollment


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


@pytest.mark.django_db
def test_lesson_download_requires_active_enrollment_unless_preview(client, settings, tmp_path):
    settings.MEDIA_ROOT = tmp_path
    instructor = User.objects.create_user(
        username="trainer", email="trainer@example.com", password="test-password"
    )
    category = CourseCategory.objects.create(name="Sciences", slug="sciences")
    course = Course.objects.create(
        title="Formation payante",
        slug="formation-payante",
        category=category,
        instructor=instructor,
        summary="Une formation publiée.",
        description="Contenu du cours",
        price=1000,
        status=Course.Status.PUBLISHED,
    )
    module = Module.objects.create(course=course, title="Module 1")
    lesson = Lesson.objects.create(
        module=module,
        title="Leçon",
        resource=SimpleUploadedFile("lesson.pdf", b"%PDF-1.4 lesson"),
    )
    preview = Lesson.objects.create(
        module=module,
        title="Aperçu",
        resource=SimpleUploadedFile("preview.pdf", b"%PDF-1.4 preview"),
        is_preview=True,
    )
    lesson_url = reverse("courses:lesson_download", kwargs={"pk": lesson.pk})
    preview_url = reverse("courses:lesson_download", kwargs={"pk": preview.pk})

    assert client.get(lesson_url).status_code == 302
    assert client.get(preview_url).status_code == 200

    student = User.objects.create_user(
        username="student", email="student@example.com", password="test-password"
    )
    client.force_login(student)
    assert client.get(lesson_url).status_code == 403

    Enrollment.objects.create(student=student, course=course, is_active=True)
    response = client.get(lesson_url)
    assert response.status_code == 200
    assert response["Content-Disposition"] == 'attachment; filename="lesson.pdf"'
