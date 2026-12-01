import pytest
from django.core.files.uploadedfile import SimpleUploadedFile
from django.urls import reverse

from apps.catalog.models import Country, Level, Subject
from apps.competitions.models import Competition, CompetitionPaper, Organization


@pytest.mark.django_db
def test_competitions_can_be_filtered_by_category(client):
    country = Country.objects.create(name="Tchad", code="TD")
    level = Level.objects.create(name="Terminale", order=1)
    national = Organization.objects.create(name="ONECS")
    international = Organization.objects.create(name="EAMAC")
    national_competition = Competition.objects.create(
        title="Concours national",
        organization=national,
        scope=Competition.Scope.NATIONAL,
        country=country,
        level=level,
        year=2025,
        is_published=True,
    )
    Competition.objects.create(
        title="Concours international",
        organization=international,
        scope=Competition.Scope.INTERNATIONAL,
        country=country,
        level=level,
        year=2025,
        is_published=True,
    )

    response = client.get(reverse("competitions:list"), {"scope": "national"})

    assert response.status_code == 200
    assert list(response.context["competitions"]) == [national_competition]
    assert b"ONECS" in response.content
    assert b"EAMAC" in response.content


@pytest.mark.django_db
def test_competition_paper_and_correction_can_be_previewed_and_downloaded(
    client, settings, tmp_path
):
    settings.MEDIA_ROOT = tmp_path
    country = Country.objects.create(name="Tchad", code="TD")
    level = Level.objects.create(name="Terminale", order=1)
    subject = Subject.objects.create(name="Mathématiques", slug="mathematiques")
    organization = Organization.objects.create(name="ONECS")
    competition = Competition.objects.create(
        title="Concours ONECS",
        organization=organization,
        scope=Competition.Scope.NATIONAL,
        country=country,
        level=level,
        year=2025,
        is_published=True,
    )
    paper = CompetitionPaper.objects.create(
        competition=competition,
        subject=subject,
        title="Sujet de mathématiques",
        file=SimpleUploadedFile("sujet.pdf", b"%PDF-1.4 sujet"),
        correction=SimpleUploadedFile("corrige.pdf", b"%PDF-1.4 corrige"),
        is_published=True,
    )

    detail = client.get(reverse("competitions:detail", kwargs={"pk": competition.pk}))
    preview = client.get(reverse("competitions:paper_preview", kwargs={"pk": paper.pk}))
    correction_preview = client.get(
        reverse("competitions:correction_preview", kwargs={"pk": paper.pk})
    )
    correction_download = client.get(
        reverse("competitions:correction_download", kwargs={"pk": paper.pk})
    )

    assert detail.status_code == 200
    assert reverse("competitions:correction_preview", kwargs={"pk": paper.pk}).encode() in detail.content
    assert preview["Content-Disposition"] == 'inline; filename="sujet.pdf"'
    assert correction_preview["Content-Disposition"] == 'inline; filename="corrige.pdf"'
    assert correction_download["Content-Disposition"] == 'attachment; filename="corrige.pdf"'


@pytest.mark.django_db
def test_competition_detail_shows_optional_notice_and_admission_details(client):
    organization = Organization.objects.create(name="ONECS")
    competition = Competition.objects.create(
        title="Concours sans localisation précisée",
        organization=organization,
        scope=Competition.Scope.NATIONAL,
        fields_of_study="Biologie",
        age_conditions="Âge maximum à confirmer",
        application_fee_min=5000,
        application_fee_max=10000,
        official_notice_url="https://example.com/avis.pdf",
        is_published=True,
    )

    response = client.get(
        reverse("competitions:detail", kwargs={"pk": competition.pk})
    )

    assert response.status_code == 200
    assert b"Biologie" in response.content
    assert b"5000" in response.content
    assert b"10000" in response.content
    assert b"https://example.com/avis.pdf" in response.content
