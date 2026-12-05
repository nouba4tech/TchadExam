import pytest
from django.core.management import call_command
from django.urls import reverse

from apps.competitions.models import Competition, CompetitionPaper


@pytest.mark.django_db
def test_seed_ise_is_idempotent_and_serves_bundled_pdfs(client):
    call_command("seed_concours_ise")
    call_command("seed_concours_ise")
    competition = Competition.objects.get(title="Concours ISE — option Économie")
    assert competition.is_published and competition.papers.count() == 7

    paper = CompetitionPaper.objects.get(bundled_file__endswith="2026-sujets.pdf")
    assert paper.has_correction
    sujet = client.get(reverse("competitions:paper_preview", args=[paper.pk]))
    corrige = client.get(reverse("competitions:correction_preview", args=[paper.pk]))
    assert sujet.status_code == 302 and sujet["Location"].endswith("papers/concours/ise-eco/2026-sujets.pdf")
    assert corrige["Location"].endswith("papers/concours/ise-eco/2026-corriges.pdf")

    page = client.get(reverse("competitions:detail", args=[competition.pk])).content.decode()
    assert "img/concours/ise-eco/2026.png" in page and 'data-show-more="4"' in page


@pytest.mark.django_db
def test_document_without_correction_has_no_correction_link(client):
    call_command("seed_concours_ise")
    paper = CompetitionPaper.objects.get(bundled_file__endswith="brochure-concours-2027.pdf")
    assert not paper.has_correction
    assert client.get(reverse("competitions:correction_preview", args=[paper.pk])).status_code == 404
