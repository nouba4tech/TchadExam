from django.core.management.base import BaseCommand
from django.db import transaction

from apps.catalog.models import Country, Level, Series, Subject
from apps.exams.models import Exam, ExamPaper


SOURCES = {
    2017: "https://tchadeducation.com/download/maths-sujet-bac-tchad-serie-d-2017/",
    2018: "https://tchadeducation.com/download/maths-sujet-bac-tchad-serie-d-2018/",
    2019: "https://tchadeducation.com/download/maths-sujet-bac-tchad-serie-d-2019/",
    2020: "https://tchadeducation.com/download/maths-sujet-bac-tchad-serie-d-2020/",
    2021: "https://tchadeducation.com/download/maths-sujet-bac-tchad-serie-d-2021/",
}


class Command(BaseCommand):
    help = "Ajoute les sujets PDF publics de mathématiques Bac D 2017–2021 au catalogue."

    @transaction.atomic
    def handle(self, *args, **options):
        country = Country.objects.get(code="TD")
        level = Level.objects.get(name="Terminale")
        series = Series.objects.get(name="D")
        subject = Subject.objects.get(slug="mathematiques")

        for year, source_url in SOURCES.items():
            exam_title = f"Baccalauréat Tchad — Série D ({year})"
            exam, _ = Exam.objects.get_or_create(
                country=country,
                year=year,
                title=exam_title,
                defaults={
                    "level": level,
                    "series": series,
                    "description": (
                        "Sujet de mathématiques de la session principale. "
                        f"Source de la copie : {source_url}"
                    ),
                    "is_published": True,
                },
            )
            paper_title = f"Sujet de mathématiques — Bac D Tchad {year}"
            bundled_file = f"papers/downloads/bac-tchad-serie-d-mathematiques-{year}.pdf"
            paper, created = ExamPaper.objects.get_or_create(
                exam=exam,
                subject=subject,
                title=paper_title,
                defaults={"bundled_file": bundled_file, "is_published": True},
            )
            if not created and not paper.file and paper.bundled_file != bundled_file:
                paper.bundled_file = bundled_file
                paper.is_published = True
                paper.save(update_fields=["bundled_file", "is_published"])

        self.stdout.write(self.style.SUCCESS("Les sujets Bac D 2017–2021 sont prêts."))
