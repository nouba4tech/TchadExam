from pathlib import Path

import pytest
from django.conf import settings
from django.core.management import call_command
from django.urls import reverse

from apps.competitions import capesa, eamac, tchad
from apps.competitions.models import Competition, CompetitionPaper


@pytest.mark.django_db
def test_seed_is_idempotent_and_grouped(client):
    call_command("seed_concours")
    call_command("seed_concours")
    competition = Competition.objects.get(title__startswith="CAPESA")
    assert competition.is_published and competition.scope == "international"
    assert competition.papers.count() == len(capesa.documents())
    assert set(competition.papers.values_list("section", flat=True)) == {
        "ISE option Économie", "ISE option Mathématiques", "ISE cycle long et Analyste Statisticien (AS)",
    }
    paper = CompetitionPaper.objects.get(bundled_file="papers/concours/capesa/maths/2010-sujets.pdf")
    assert client.get(reverse("competitions:correction_preview", args=[paper.pk]))["Location"].endswith(
        "papers/concours/capesa/maths/2010-corriges.pdf"
    )
    page = client.get(reverse("competitions:detail", args=[competition.pk])).content.decode()
    assert page.count('class="doc-section"') == 3 and "img/concours/capesa/eco-2026.png" in page


@pytest.mark.django_db
def test_eamac_is_published_by_cycle(client):
    call_command("seed_concours")
    competition = Competition.objects.get(title__startswith="EAMAC")
    assert competition.papers.count() == len(eamac.documents()) == 47
    page = client.get(reverse("competitions:detail", args=[competition.pk])).content.decode()
    assert "Cycle ingénieur" in page and "Contrôleur de la circulation aérienne (CCA)" in page


@pytest.mark.django_db
def test_list_shows_international_first_with_document_count(client):
    call_command("seed_concours")
    content = client.get(reverse("competitions:list")).content.decode()
    assert "Concours internationaux" in content
    assert f"{len(capesa.documents())} documents" in content and "47 documents" in content


def test_all_bundled_files_exist():
    root = Path(settings.BASE_DIR) / "static"
    for doc in capesa.documents() + eamac.documents() + tchad.documents():
        for path in (doc["file"], doc["correction"], doc["cover"]):
            assert not path or (root / path).exists(), path


@pytest.mark.django_db
def test_national_papers_attached_to_existing_competitions(client):
    from apps.catalog.models import Country, Level  # noqa: F401
    from apps.competitions.models import Organization

    org = Organization.objects.create(name="ONECS - Office National des Examens et Concours du Supérieur")
    ens = Competition.objects.create(title="École Normale Supérieure - Bongor", organization=org, scope="national", is_published=True)
    call_command("seed_concours")
    call_command("seed_concours")
    assert ens.papers.count() == len(tchad.documents("ens-bongor")) == 10
    assert Competition.objects.get(title="ENASTIC - Sarh").papers.count() == 2
    assert Competition.objects.get(title__startswith="INSPM").scope == "national"
    page = client.get(reverse("competitions:detail", args=[ens.pk])).content.decode()
    assert "img/concours/tchad/" in page and "session non datée" in page
