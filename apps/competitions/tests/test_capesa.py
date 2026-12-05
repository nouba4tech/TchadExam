import pytest
from django.core.management import call_command
from django.urls import reverse

from apps.competitions.models import Competition, CompetitionPaper


@pytest.mark.django_db
def test_capesa_seed_is_idempotent_and_grouped(client):
    call_command("seed_concours_capesa")
    call_command("seed_concours_capesa")
    competition = Competition.objects.get(title__startswith="CAPESA")
    assert competition.is_published and competition.scope == "international"
    assert competition.papers.count() == 28
    assert set(competition.papers.values_list("section", flat=True)) == {
        "ISE option Économie", "ISE option Mathématiques", "ISE cycle long et Analyste Statisticien (AS)",
    }
    paper = CompetitionPaper.objects.get(bundled_file="papers/concours/capesa/maths/2025-sujets.pdf")
    assert client.get(reverse("competitions:correction_preview", args=[paper.pk]))["Location"].endswith(
        "papers/concours/capesa/maths/2025-corriges.pdf"
    )
    page = client.get(reverse("competitions:detail", args=[competition.pk])).content.decode()
    assert page.count('class="doc-section"') == 3 and "img/concours/capesa/eco-2026.png" in page


@pytest.mark.django_db
def test_list_shows_international_first_with_document_count(client):
    call_command("seed_concours_capesa")
    content = client.get(reverse("competitions:list")).content.decode()
    assert "Concours internationaux" in content and "28 documents" in content


@pytest.mark.django_db
def test_capesa_static_files_exist():
    from pathlib import Path

    from django.conf import settings

    from apps.competitions.capesa import documents

    root = Path(settings.BASE_DIR) / "static"
    for doc in documents():
        for path in (doc["file"], doc["correction"], doc["cover"]):
            assert not path or (root / path).exists(), path
