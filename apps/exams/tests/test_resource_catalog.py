from io import BytesIO

import pytest

from django.urls import reverse

from django.core.files.uploadedfile import SimpleUploadedFile
from django.core.management import call_command
from PIL import Image

from apps.catalog.models import Country, Level, Series, Subject
from apps.exams.models import Exam, ExamPaper, StudyResource


@pytest.mark.django_db
def test_seed_study_resources_is_idempotent(settings, tmp_path):
    settings.MEDIA_ROOT = tmp_path

    Level.objects.create(name="Terminale", order=4)
    Level.objects.create(name="Supérieur", order=5)
    Subject.objects.create(name="Mathématiques", slug="mathematiques")
    Subject.objects.create(name="Physique-Chimie", slug="physique-chimie")
    Subject.objects.create(name="Biologie / SVT", slug="biologie-svt")

    call_command("seed_study_resources")
    count = StudyResource.objects.count()
    call_command("seed_study_resources")

    assert count > 0
    assert StudyResource.objects.count() == count


@pytest.mark.django_db
def test_resource_search_matches_title_keywords_and_level(client):
    level = Level.objects.create(name="Première", order=1)
    other_level = Level.objects.create(name="Seconde", order=2)
    subject = Subject.objects.create(name="Physique-Chimie", slug="physique-chimie")
    series_c = Series.objects.create(name="C", level=level)
    series_d = Series.objects.create(name="D", level=level)
    resource = StudyResource.objects.create(
        title="Top Chrono — Physique & Chimie, Première C & D",
        resource_type=StudyResource.ResourceType.STUDY_GUIDE,
        source="Top Chrono",
        source_filename="Top Chrono PC 1ère C & D.pdf",
        subject=subject,
        level=level,
        page_count=396,
        is_published=True,
    )
    resource.series.add(series_c, series_d)
    other_resource = StudyResource.objects.create(
        title="Corrigé de chimie en Seconde",
        source="Jean-Pierre Lecoutre",
        subject=subject,
        level=other_level,
        is_published=True,
    )

    response = client.get(
        reverse("exams:resources"),
        {"q": "chimie chrono", "level": level.pk},
    )

    assert response.status_code == 200
    assert list(response.context["resources"]) == [resource]
    assert reverse("exams:resource_cover", kwargs={"pk": resource.pk}).encode() in response.content
    assert b"Top Chrono" in response.content
    assert other_resource.title.encode() not in response.content
    assert b"Archives de concours" not in response.content

    source_only_search = client.get(
        reverse("exams:resources"),
        {"q": "Jean-Pierre", "level": other_level.pk},
    )
    assert list(source_only_search.context["resources"]) == []

    series_search = client.get(
        reverse("exams:resources"),
        {"series": series_d.pk},
    )
    assert list(series_search.context["resources"]) == [resource]


@pytest.mark.django_db
def test_resource_series_filter_and_external_bac_reference(client):
    level = Level.objects.create(name="Terminale", order=4)
    subject = Subject.objects.create(name="Mathématiques", slug="mathematiques")
    series_a4 = Series.objects.create(name="A4", level=level)
    series_d = Series.objects.create(name="D", level=level)
    a4_resource = StudyResource.objects.create(
        title="Mathématiques — Bac Tchad Série A4 2024",
        resource_type=StudyResource.ResourceType.BAC_PAPER,
        subject=subject,
        level=level,
        source_url="https://tchadeducation.com/download/maths-sujet-bac-tchad-serie-a4-et-ab-2024/",
        is_published=True,
    )
    a4_resource.series.add(series_a4)
    d_resource = StudyResource.objects.create(
        title="Sujet — Bac D",
        subject=subject,
        level=level,
        is_published=True,
    )
    d_resource.series.add(series_d)

    response = client.get(reverse("exams:resources"), {"series": series_a4.pk})
    detail = client.get(reverse("exams:resource_detail", kwargs={"pk": a4_resource.pk}))

    assert response.status_code == 200
    assert list(response.context["resources"]) == [a4_resource]
    assert a4_resource.title.encode() in response.content
    assert d_resource.title.encode() not in response.content
    assert b"Consulter la source" in response.content
    assert b"Consulter le sujet chez la source" in detail.content
    assert a4_resource.source_url.encode() in detail.content


@pytest.mark.django_db
def test_resource_cover_is_a_subject_specific_svg_and_escapes_titles(client):
    level = Level.objects.create(name="Supérieur", order=1)
    subject = Subject.objects.create(name="Mathématiques", slug="mathematiques")
    resource = StudyResource.objects.create(
        title="Statistique & probabilités <cours>",
        subject=subject,
        level=level,
        is_published=True,
    )

    response = client.get(reverse("exams:resource_cover", kwargs={"pk": resource.pk}))

    assert response.status_code == 200
    assert response["Content-Type"] == "image/svg+xml; charset=utf-8"
    assert response["Cache-Control"] == "public, max-age=3600"
    assert b"Statistique &amp; probabilit" in response.content
    assert b"&lt;cours&gt;" in response.content
    assert b"<script>" not in response.content
    assert b"<rect x=\"734\"" in response.content


@pytest.mark.django_db
def test_generated_resource_covers_vary_by_document(client):
    level = Level.objects.create(name="Terminale", order=1)
    subject = Subject.objects.create(name="Mathématiques", slug="mathematiques")
    resources = [
        StudyResource.objects.create(
            title=f"Mathématiques — sujet {year}",
            subject=subject,
            level=level,
            is_published=True,
        )
        for year in range(2010, 2020)
    ]

    covers = [
        client.get(reverse("exams:resource_cover", kwargs={"pk": resource.pk})).content.decode()
        for resource in resources
    ]
    background_colors = {
        cover.split('<stop stop-color="', 1)[1].split('"', 1)[0]
        for cover in covers
    }

    assert len(background_colors) > 1
    assert len(set(covers)) == len(covers)


@pytest.mark.django_db
def test_uploaded_resource_cover_overrides_generated_cover(client, settings, tmp_path):
    settings.MEDIA_ROOT = tmp_path
    image = BytesIO()
    Image.new("RGB", (8, 6), color="#1762d1").save(image, format="PNG")
    level = Level.objects.create(name="Première", order=1)
    subject = Subject.objects.create(name="Physique-Chimie", slug="physique-chimie")
    resource = StudyResource.objects.create(
        title="Manuel de physique",
        subject=subject,
        level=level,
        cover_image=SimpleUploadedFile("couverture.png", image.getvalue(), content_type="image/png"),
        is_published=True,
    )

    response = client.get(reverse("exams:resource_cover", kwargs={"pk": resource.pk}))

    assert response.status_code == 200
    assert response["Content-Type"] == "image/png"
    assert b"".join(response.streaming_content) == image.getvalue()


@pytest.mark.django_db
def test_unpublished_resource_cover_is_not_public(client):
    level = Level.objects.create(name="Seconde", order=1)
    subject = Subject.objects.create(name="Physique-Chimie", slug="physique-chimie")
    resource = StudyResource.objects.create(title="Cours privé", subject=subject, level=level)

    response = client.get(reverse("exams:resource_cover", kwargs={"pk": resource.pk}))

    assert response.status_code == 404


@pytest.mark.django_db
def test_resource_without_public_pdf_has_reference_only_notice(client):
    level = Level.objects.create(name="Première", order=1)
    subject = Subject.objects.create(name="Physique-Chimie", slug="physique-chimie")
    resource = StudyResource.objects.create(
        title="Top Chrono — Physique & Chimie, Première C & D",
        resource_type=StudyResource.ResourceType.STUDY_GUIDE,
        subject=subject,
        level=level,
        is_published=True,
    )

    response = client.get(reverse("exams:resource_detail", kwargs={"pk": resource.pk}))
    download = client.get(reverse("exams:resource_download", kwargs={"pk": resource.pk}))
    preview = client.get(reverse("exams:resource_preview", kwargs={"pk": resource.pk}))

    assert response.status_code == 200
    assert "n’est pas publié" in response.content.decode()
    assert download.status_code == 404
    assert preview.status_code == 404


@pytest.mark.django_db
def test_published_resource_pdf_can_be_previewed_inline(client, settings, tmp_path):
    settings.MEDIA_ROOT = tmp_path
    level = Level.objects.create(name="Première", order=1)
    subject = Subject.objects.create(name="Physique-Chimie", slug="physique-chimie")
    resource = StudyResource.objects.create(
        title="Cours de chimie",
        resource_type=StudyResource.ResourceType.COURSE_NOTES,
        subject=subject,
        level=level,
        file=SimpleUploadedFile("chimie.pdf", b"%PDF-1.4 preview"),
        is_published=True,
    )

    response = client.get(reverse("exams:resource_preview", kwargs={"pk": resource.pk}))
    detail = client.get(reverse("exams:resource_detail", kwargs={"pk": resource.pk}))

    assert response.status_code == 200
    assert response["Content-Type"] == "application/pdf"
    assert response["Content-Disposition"] == 'inline; filename="chimie.pdf"'
    assert response["X-Frame-Options"] == "SAMEORIGIN"
    assert b"".join(response.streaming_content) == b"%PDF-1.4 preview"
    assert detail.status_code == 200
    assert reverse("exams:resource_preview", kwargs={"pk": resource.pk}).encode() in detail.content


@pytest.mark.django_db
def test_exam_papers_can_be_filtered_by_level(client):
    country = Country.objects.create(name="Tchad", code="TD")
    level = Level.objects.create(name="Première", order=1)
    other_level = Level.objects.create(name="Terminale", order=2)
    subject = Subject.objects.create(name="Mathématiques", slug="mathematiques")
    exam = Exam.objects.create(
        title="Examen de Première",
        country=country,
        level=level,
        year=2025,
        is_published=True,
    )
    other_exam = Exam.objects.create(
        title="Examen de Terminale",
        country=country,
        level=other_level,
        year=2025,
        is_published=True,
    )
    paper = ExamPaper.objects.create(
        exam=exam,
        subject=subject,
        title="Sujet de Première",
        file=SimpleUploadedFile("premiere.pdf", b"%PDF-1.4 test"),
        is_published=True,
    )
    ExamPaper.objects.create(
        exam=other_exam,
        subject=subject,
        title="Sujet de Terminale",
        file=SimpleUploadedFile("terminale.pdf", b"%PDF-1.4 test"),
        is_published=True,
    )

    response = client.get(reverse("exams:papers"), {"level": level.pk})

    assert response.status_code == 200
    assert list(response.context["papers"]) == [paper]


@pytest.mark.django_db
def test_published_paper_has_direct_download(client, settings, tmp_path):
    settings.MEDIA_ROOT = tmp_path
    country = Country.objects.create(name="Tchad", code="TD")
    level = Level.objects.create(name="Terminale", order=2)
    subject = Subject.objects.create(name="Mathématiques", slug="mathematiques")
    exam = Exam.objects.create(
        title="Baccalauréat",
        country=country,
        level=level,
        year=2025,
        is_published=True,
    )
    paper = ExamPaper.objects.create(
        exam=exam,
        subject=subject,
        title="Sujet de mathématiques",
        file=SimpleUploadedFile("bac.pdf", b"%PDF-1.4 test"),
        is_published=True,
    )

    response = client.get(reverse("exams:download", kwargs={"pk": paper.pk}))
    preview = client.get(reverse("exams:preview", kwargs={"pk": paper.pk}))
    detail = client.get(reverse("exams:paper_detail", kwargs={"pk": paper.pk}))
    listing = client.get(reverse("exams:papers"))

    assert response.status_code == 200
    assert response["Content-Disposition"] == 'attachment; filename="bac.pdf"'
    assert b"".join(response.streaming_content) == b"%PDF-1.4 test"
    assert preview.status_code == 200
    assert preview["Content-Type"] == "application/pdf"
    assert preview["Content-Disposition"] == 'inline; filename="bac.pdf"'
    assert preview["X-Frame-Options"] == "SAMEORIGIN"
    assert b"".join(preview.streaming_content) == b"%PDF-1.4 test"
    assert reverse("exams:preview", kwargs={"pk": paper.pk}).encode() in detail.content
    preview_link = (
        f'href="{reverse("exams:paper_detail", kwargs={"pk": paper.pk})}">'
        "Aperçu</a>"
    ).encode()
    assert preview_link in listing.content
    assert "Tu peux parcourir le sujet dans l’aperçu".encode() in detail.content
    assert detail.content.index(b"<iframe") < detail.content.index(
        "Télécharger le sujet PDF".encode()
    )


@pytest.mark.django_db
def test_published_paper_can_redirect_to_a_bundled_static_pdf(client):
    country = Country.objects.create(name="Tchad", code="TD")
    level = Level.objects.create(name="Terminale", order=1)
    subject = Subject.objects.create(name="Mathématiques", slug="mathematiques")
    exam = Exam.objects.create(
        title="Baccalauréat Série D",
        country=country,
        level=level,
        year=2021,
        is_published=True,
    )
    paper = ExamPaper.objects.create(
        exam=exam,
        subject=subject,
        title="Sujet de mathématiques — Bac D 2021",
        bundled_file="papers/downloads/bac-tchad-serie-d-mathematiques-2021.pdf",
        is_published=True,
    )

    response = client.get(reverse("exams:download", kwargs={"pk": paper.pk}))
    preview = client.get(reverse("exams:preview", kwargs={"pk": paper.pk}))
    listing = client.get(reverse("exams:papers"))

    assert response.status_code == 302
    assert response["Location"] == "/static/papers/downloads/bac-tchad-serie-d-mathematiques-2021.pdf"
    assert preview.status_code == 302
    assert preview["Location"] == "/static/papers/downloads/bac-tchad-serie-d-mathematiques-2021.pdf"
    assert preview["X-Frame-Options"] == "SAMEORIGIN"
    assert b'href="/static/papers/downloads/bac-tchad-serie-d-mathematiques-2021.pdf" download' in listing.content
    paper.refresh_from_db()
    assert paper.download_count == 1


@pytest.mark.django_db
def test_external_paper_links_to_transcription_without_pdf_preview(client):
    source_url = "https://sunudaara.com/bac/bac-maths-d-tchad-2016"
    listing = client.get(reverse("exams:papers"), {"year": 2016})

    assert listing.status_code == 200
    assert "Choisis « Aperçu »".encode() in listing.content
    assert "Transcription textuelle à consulter".encode() in listing.content
    assert source_url.encode() in listing.content
    assert b"icon-globe" in listing.content
    assert b"target=\"_blank\" rel=\"noopener noreferrer\"" in listing.content
    assert b"Sujet de math\xc3\xa9matiques" in listing.content
    assert b"2016" in listing.content


@pytest.mark.django_db
def test_public_physics_pdfs_are_listed_with_source_preview_links(client):
    level = Level.objects.create(name="Terminale", order=1)
    subject = Subject.objects.create(name="Physique-Chimie", slug="physique-chimie")
    Series.objects.create(name="D", level=level)

    response = client.get(
        reverse("exams:papers"),
        {"subject": subject.pk, "year": 2019},
    )

    assert response.status_code == 200
    papers = list(response.context["papers"])
    assert len(papers) == 1
    paper = papers[0]
    assert paper.title == "Sujet de Physique-Chimie — Bac D Tchad 2019"
    assert paper.is_external_pdf is True
    assert paper.source_url == (
        "https://tchadeducation.com/wp-content/uploads/2022/03/"
        "Sujet-de-Physique-Chimie-Bac-D-2019.pdf"
    )
    assert paper.source_page_url.endswith(
        "/download/physique-chimie-sujet-bac-tchad-serie-d-20019/"
    )
    assert b'href="https://tchadeducation.com/wp-content/uploads/2022/03/' in response.content
    assert b'href="https://tchadeducation.com/download/physique-chimie-sujet-bac-tchad-serie-d-20019/"' in response.content
    assert 'Aperçu <svg class="icon icon-arrow-up-right'.encode() in response.content


@pytest.mark.django_db
def test_public_biology_pdfs_are_filterable_without_a_database_subject(client):
    level = Level.objects.create(name="Terminale", order=1)
    Series.objects.create(name="D", level=level)

    response = client.get(
        reverse("exams:papers"),
        {"subject": "external:biologie"},
    )

    assert response.status_code == 200
    papers = list(response.context["papers"])
    assert [paper.exam.year for paper in papers] == list(range(2023, 2013, -1))
    assert all(paper.is_external_pdf for paper in papers)
    assert all(paper.subject.name == "Biologie / SVT" for paper in papers)
    assert "external:biologie" in response.content.decode()
    assert b"https://tchadeducation.com/wp-content/uploads/2024/01/Sujet-de-SVT-Bac-D-2023-Tchad.pdf" in response.content
    assert b"https://tchadeducation.com/wp-content/uploads/2022/04/Sujet-de-Biologie-Bac-D-2014.pdf" in response.content


@pytest.mark.django_db
def test_bac_d_seed_command_is_safe_to_run_more_than_once():
    country = Country.objects.create(name="Tchad", code="TD")
    level = Level.objects.create(name="Terminale", order=1)
    Series.objects.create(name="D", level=level)
    Subject.objects.create(name="Mathématiques", slug="mathematiques")

    call_command("seed_bac_d_papers")
    call_command("seed_bac_d_papers")

    assert Exam.objects.filter(country=country, year__range=(2017, 2021)).count() == 5
    assert ExamPaper.objects.filter(bundled_file__startswith="papers/").count() == 5


@pytest.mark.django_db
def test_seeded_public_bac_pdf_is_previewed_as_the_subject(client):
    level = Level.objects.create(name="Terminale", order=1)
    Series.objects.create(name="D", level=level)

    call_command("seed_study_resources")
    resource = StudyResource.objects.get(external_pdf_url__endswith="Sujet-de-SVT-Bac-D-2023-Tchad.pdf")
    response = client.get(resource.get_absolute_url())

    assert resource.external_pdf_url == (
        "https://tchadeducation.com/wp-content/uploads/2024/01/"
        "Sujet-de-SVT-Bac-D-2023-Tchad.pdf"
    )
    assert f'<iframe src="{resource.external_pdf_url}"'.encode() in response.content
    assert resource.source_url.encode() in response.content
