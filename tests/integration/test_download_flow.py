import pytest
from django.core.files.uploadedfile import SimpleUploadedFile
from django.urls import reverse

from apps.catalog.models import Country, Level, Subject
from apps.exams.models import Exam, ExamPaper


@pytest.mark.django_db
def test_published_paper_is_visible_to_visitor(client):
    country = Country.objects.create(name="Tchad", code="TD")
    level = Level.objects.create(name="Terminale", order=1)
    subject = Subject.objects.create(name="Mathématiques", slug="mathematiques")
    exam = Exam.objects.create(
        title="Baccalauréat", country=country, level=level, year=2025, is_published=True
    )
    paper = ExamPaper.objects.create(
        exam=exam,
        subject=subject,
        title="Épreuve de mathématiques",
        file=SimpleUploadedFile("sujet.pdf", b"%PDF-1.4 test", content_type="application/pdf"),
        is_published=True,
    )

    response = client.get(reverse("exams:paper_detail", kwargs={"pk": paper.pk}))

    assert response.status_code == 200
    assert b"preuve de math" in response.content

    download = client.get(reverse("exams:download", kwargs={"pk": paper.pk}))
    paper.refresh_from_db()
    assert download.status_code == 200
    assert download["Content-Disposition"].startswith("attachment;")
    assert paper.download_count == 1
