import pytest
from django.core.management import call_command
from django.urls import reverse

from apps.catalog.models import Series
from apps.exams.management.commands.import_banque_sujets import parse_filename
from apps.exams.models import ExamPaper


def test_parse_filename():
    assert parse_filename("sujet_serie-c-d_2e-tour.pdf") == ("sujet", ["C", "D"], True)
    assert parse_filename("sujet.pdf") == ("sujet", [], False)
    assert parse_filename("correction_serie-d.pdf") == ("correction", ["D"], False)


@pytest.mark.django_db
def test_import_is_idempotent_and_links_series_and_corrections(client):
    call_command("import_banque_sujets")
    count = ExamPaper.objects.count()
    call_command("import_banque_sujets")
    assert count >= 150
    assert ExamPaper.objects.count() == count

    # Un sujet commun A4/AB apparaît sous chacune des deux séries.
    shared = ExamPaper.objects.filter(bundled_file="papers/banque/baccalaureat/mathematiques/2023/sujet_serie-a4-ab.pdf")
    assert sorted(shared.values_list("exam__series__name", flat=True)) == ["A4", "AB"]
    assert Series.objects.filter(name="G2").exists()

    # Les sujets « non vérifié » restent en attente de relecture.
    assert not ExamPaper.objects.filter(
        bundled_file="papers/banque/baccalaureat/anglais/2024/sujet_serie-a4-ab.pdf", is_published=True
    ).exists()

    paper = ExamPaper.objects.get(title="Sujet de mathématiques — Bac D Tchad 2014")
    assert paper.bundled_correction == "papers/banque/baccalaureat/mathematiques/2014/correction_serie-d.pdf"
    response = client.get(reverse("exams:correction_download", args=[paper.pk]))
    assert response["Location"].endswith("correction_serie-d.pdf")

    bef = ExamPaper.objects.filter(exam__level__name="Troisième").first()
    assert bef is not None and bef.exam.series is None
    assert client.get(reverse("exams:paper_detail", args=[bef.pk])).status_code == 200
