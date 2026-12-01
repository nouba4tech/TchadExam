import hashlib
import re
import shutil
from pathlib import Path

from django.core.management.base import BaseCommand
from django.db import transaction
from django.utils.text import slugify

from apps.catalog.models import Level, Series, Subject
from apps.exams.models import StudyResource


DESCRIPTORS = [
    ("Annale du baccalauréat sénégalais -1.pdf", "Annales du baccalauréat sénégalais — Mathématiques 1998–2009",
     "exercises", "Mathématiques", "Terminale", "Sujet et corrigés des mathématiques au baccalauréat sénégalais.",
     153),
    ("BaccalaureatS (2).pdf", "Le baccalauréat scientifique et son contexte depuis 1962",
     "course_notes", "Mathématiques", "Supérieur", "Étude historique du baccalauréat scientifique.", 83),
    ("baccmaths.pdf", "Corrigés de tous les sujets de mathématiques — Mauritanie",
     "exercises", "Mathématiques", "Terminale", "Corrigés des sujets de mathématiques des séries C et TMGM.", 195),
    ("Bac tchad série D.pdf", "Baccalauréat tchadien — Série D",
     "exercises", "Mathématiques", "Terminale", "Document de révision et sujets du baccalauréat tchadien, série D.", 16),
    ("Corrige_Preparation_BACC_D_2026.pdf", "Corrigé — Préparation au baccalauréat D 2026",
     "exercises", "Mathématiques", "Terminale", "Corrigé d’exercices de préparation au baccalauréat série D.", 5),
    ("corrigé BAC 2025 SVT.pdf", "Corrigé — Baccalauréat SVT 2025",
     "exercises", "Biologie / SVT", "Terminale", "Corrigé officiel ou pédagogique du baccalauréat SVT 2025.", 5),
    ("corrigé bac D svt 2026.pdf", "Corrigé — Baccalauréat D SVT 2026",
     "exercises", "Biologie / SVT", "Terminale", "Corrigé du baccalauréat série D, épreuve SVT 2026.", 21),
    ("exercice_bac_tchad_2026.pdf", "Exercice de mathématiques — Bac Tchad 2026",
     "exercises", "Mathématiques", "Terminale", "Énoncé portant sur l’étude de fonction et le calcul d’aire.", 2),
    ("MATHS BAC BLANC No2-1.pdf", "Mathématiques — Bac blanc n°2",
     "exercises", "Mathématiques", "Terminale", "Sujet du second bac blanc de mathématiques.", 2),
    ("Physique-chimie-_-Baccalaureat-general_J1_-21-PYCJ1PO1.pdf",
     "Physique-Chimie — Baccalauréat général 2021",
     "exercises", "Physique-Chimie", "Terminale", "Sujet officiel de physique-chimie, session générale 2021.", 19),
    ("Togo-BAC-Maths-C-E-2019.pdf", "Mathématiques — Baccalauréat Togo 2019, séries C/E",
     "exercises", "Mathématiques", "Terminale", "Sujet officiel du baccalauréat togolais 2019, séries C et E.", 3),
    ("Togo-BAC-SP-Serie-Serie-D-2019.pdf", "Sciences physiques — Baccalauréat Togo 2019, série D",
     "exercises", "Physique-Chimie", "Terminale", "Sujet officiel de sciences physiques du baccalauréat togolais 2019.", 3),
    ("Togo-BAC-SP-Series-C-E-2019.pdf", "Sciences physiques — Baccalauréat Togo 2019, séries C/E",
     "exercises", "Physique-Chimie", "Terminale", "Sujet officiel de sciences physiques du baccalauréat togolais 2019.", 3),
    ("Bac blanc PC série C 26.pdf", "Bac blanc de Physique-Chimie — Série C, 2026",
     "bac_paper", "Physique-Chimie", "Terminale", "Sujet de bac blanc de physique-chimie, série C.", 9),
]

SERIES_ASSIGNMENTS = {
    "Top Chrono PC 1ère C & D.pdf": ("C", "D"),
    "Bac tchad série D.pdf": ("D",),
    "Corrige_Preparation_BACC_D_2026.pdf": ("D",),
    "corrigé bac D svt 2026.pdf": ("D",),
    "Bac blanc PC série C 26.pdf": ("C",),
}

BAC_REFERENCES = [
    (
        "Mathématiques — Bac Tchad Série A4 et AB 2024",
        "Mathématiques",
        ("A4", "AB"),
        "https://tchadeducation.com/download/maths-sujet-bac-tchad-serie-a4-et-ab-2024/",
    ),
    (
        "Mathématiques — Bac Tchad Série A4 2024, second tour",
        "Mathématiques",
        ("A4",),
        "https://tchadeducation.com/download/maths-sujet-bac-tchad-serie-a4-2024-2nd-tour/",
    ),
    (
        "Mathématiques — Bac Tchad Série C 2023",
        "Mathématiques",
        ("C",),
        "https://tchadeducation.com/download/maths-sujet-bac-tchad-serie-c-2023/",
    ),
    (
        "Mathématiques — Bac Tchad Séries C et E 2021",
        "Mathématiques",
        ("C", "E"),
        "https://tchadeducation.com/download/maths-sujet-bac-tchad-serie-c-et-e-2021/",
    ),
    (
        "Physique-Chimie — Bac Tchad Séries C et E 2022",
        "Physique-Chimie",
        ("C", "E"),
        "https://tchadeducation.com/download/physique-chimie-sujet-bac-tchad-serie-c-et-e-2022/",
    ),
    (
        "SVT — Bac Tchad Série C 2023",
        "Biologie / SVT",
        ("C",),
        "https://tchadeducation.com/download/svt-sujet-bac-tchad-serie-c-2023/",
    ),
    (
        "Mathématiques — Bac Tchad Série D 2023",
        "Mathématiques",
        ("D",),
        "https://tchadeducation.com/download/maths-sujet-bac-tchad-serie-d-2023/",
    ),
    (
        "Physique-Chimie — Bac Tchad Série D 2022",
        "Physique-Chimie",
        ("D",),
        "https://tchadeducation.com/download/physique-chimie-sujet-bac-tchad-serie-d-2022/",
    ),
    (
        "SVT — Bac Tchad Série D 2023",
        "Biologie / SVT",
        ("D",),
        "https://tchadeducation.com/download/svt-sujet-bac-tchad-serie-d-2023/",
    ),
]

BAC_REFERENCE_GROUPS = [
    ("Mathématiques", ("A4", "AB"), "Série A4 et AB", "maths-sujet-bac-tchad-serie-a4-et-ab", (2024,)),
    ("Mathématiques", ("A4",), "Série A4", "maths-sujet-bac-tchad-serie-a4", (2024,)),
    ("Mathématiques", ("C",), "Série C", "maths-sujet-bac-tchad-serie-c", (2023, 2022)),
    ("Mathématiques", ("C", "E"), "Séries C et E", "maths-sujet-bac-tchad-serie-c-et-e", (2021, 2020, 2019, 2018, 2017)),
    ("Mathématiques", ("D",), "Série D", "maths-sujet-bac-tchad-serie-d", (2023, 2022)),
    ("Physique-Chimie", ("C", "E"), "Séries C et E", "physique-chimie-sujet-bac-tchad-serie-c-et-e", (2022, 2021, 2020, 2019)),
    ("Physique-Chimie", ("D",), "Série D", "physique-chimie-sujet-bac-tchad-serie-d", (2022, 2019)),
    ("Biologie / SVT", ("C",), "Série C", "svt-sujet-bac-tchad-serie-c", (2023, 2022, 2021, 2020, 2019)),
    ("Biologie / SVT", ("D",), "Série D", "svt-sujet-bac-tchad-serie-d", tuple(range(2023, 2013, -1))),
    ("Français", ("A4", "AB"), "Séries A4 et AB", "francais-sujet-bac-tchad-serie-a4-et-ab", (2023, 2022, 2021, 2019, 2018, 2016)),
    ("Français", ("C", "D", "E"), "Séries C, D et E", "francais-sujet-bac-tchad-serie-c-d-et-e", (2022, 2021, 2020, 2018, 2016, 2015)),
    ("Histoire-Géographie", ("A4", "AB"), "Séries A4 et AB", "histoire-geographie-sujet-bac-tchad-serie-a4-et-ab", tuple(range(2024, 2015, -1))),
    ("Histoire-Géographie", ("C", "D"), "Séries C et D", "histoire-geographie-sujet-bac-tchad-serie-c-et-d", (2023, 2022)),
    ("Philosophie", ("A4", "AB"), "Séries A4 et AB", "philosophie-sujet-bac-tchad-serie-a4-et-ab", tuple(range(2024, 2015, -1))),
    ("Philosophie", ("C", "D", "E"), "Séries C, D et E", "philosophie-sujet-bac-tchad-serie-c-d-et-e", (2022, 2021, 2020, 2018, 2015)),
    ("Anglais", ("A4", "AB"), "Séries A4 et AB", "anglais-sujet-bac-tchad-serie-a4-et-ab", (2024, 2023, 2022, 2019, 2018, 2017, 2016, 2014)),
    ("Anglais", ("C", "D"), "Séries C et D", "anglais-sujet-bac-tchad-serie-c-et-d", (2022, 2021, 2020, 2018, 2015)),
]

PUBLIC_BAC_D_PDFS = {
    ("Physique-Chimie", 2019): (
        "https://tchadeducation.com/wp-content/uploads/2022/03/"
        "Sujet-de-Physique-Chimie-Bac-D-2019.pdf"
    ),
    ("Physique-Chimie", 2022): (
        "https://tchadeducation.com/wp-content/uploads/2022/06/"
        "Sujet-de-Physique-Chimie-Bac-D-2022.pdf"
    ),
    ("Biologie / SVT", 2014): (
        "https://tchadeducation.com/wp-content/uploads/2022/04/"
        "Sujet-de-Biologie-Bac-D-2014.pdf"
    ),
    ("Biologie / SVT", 2015): (
        "https://tchadeducation.com/wp-content/uploads/2022/07/"
        "Sujet-de-SVT-Bac-D-2015-Tchad.pdf"
    ),
    ("Biologie / SVT", 2016): (
        "https://tchadeducation.com/wp-content/uploads/2022/07/"
        "Sujet-de-SVT-Bac-D-2016-Tchad.pdf"
    ),
    ("Biologie / SVT", 2017): (
        "https://tchadeducation.com/wp-content/uploads/2022/12/"
        "Sujet-de-SVT-Bac-D-2017-Tchad.pdf"
    ),
    ("Biologie / SVT", 2018): (
        "https://tchadeducation.com/wp-content/uploads/2022/12/"
        "Sujet-de-SVT-Bac-D-2018-Tchad.pdf"
    ),
    ("Biologie / SVT", 2019): (
        "https://tchadeducation.com/wp-content/uploads/2022/04/"
        "Sujet-de-Biologie-Bac-D-2019.pdf"
    ),
    ("Biologie / SVT", 2020): (
        "https://tchadeducation.com/wp-content/uploads/2022/03/"
        "Sujet-de-Biologie-Bac-D-2020.pdf"
    ),
    ("Biologie / SVT", 2021): (
        "https://tchadeducation.com/wp-content/uploads/2022/03/"
        "Sujet-de-Biologie-Bac-D-2021.pdf"
    ),
    ("Biologie / SVT", 2022): (
        "https://tchadeducation.com/wp-content/uploads/2022/06/"
        "Sujet-de-SVT-Bac-D-2022-Tchad.pdf"
    ),
    ("Biologie / SVT", 2023): (
        "https://tchadeducation.com/wp-content/uploads/2024/01/"
        "Sujet-de-SVT-Bac-D-2023-Tchad.pdf"
    ),
}

BAC_D_MATHS_PAPERS = tuple(
    (f"bac-tchad-serie-d-mathematiques-{year}.pdf", year)
    for year in range(2017, 2022)
)

SERIES_NAMES = ("A4", "A4A", "AB", "C", "D", "E")


class Command(BaseCommand):
    help = "Classe les nouveaux PDF vérifiés dans le catalogue des ressources."

    @transaction.atomic
    def handle(self, *args, **options):
        source_dir = Path(__file__).resolve().parents[4] / "Sujets"
        static_dir = Path(__file__).resolve().parents[4] / "static" / "papers" / "resources"
        static_dir.mkdir(parents=True, exist_ok=True)
        level, _ = Level.objects.get_or_create(
            name="Terminale",
            defaults={"order": 4},
        )
        series_by_name = {
            name: self.ensure_series(name, level)
            for name in SERIES_NAMES
        }

        added = 0
        skipped = 0
        for filename, title, resource_type, subject_name, level_name, description, page_count in DESCRIPTORS:
            source = source_dir / filename
            bundled = static_dir / filename
            if not source.exists() and bundled.exists():
                source = bundled
            if not source.exists():
                skipped += 1
                continue

            existing = StudyResource.objects.filter(source_filename=filename).first()
            if existing:
                if not bundled.exists():
                    if source != bundled:
                        shutil.copy2(source, bundled)
                existing.bundled_file = f"papers/resources/{source.name}"
                existing.file = ""
                existing.resource_type = (
                    StudyResource.ResourceType.BAC_PAPER
                    if filename == "Bac tchad série D.pdf"
                    else existing.resource_type
                )
                existing.save(update_fields=["bundled_file", "file", "resource_type"])
                existing.series.set(
                    series_by_name[series_name]
                    for series_name in SERIES_ASSIGNMENTS.get(filename, ())
                )
                skipped += 1
                continue

            subject = self.ensure_subject(subject_name)
            resource_level, _ = Level.objects.get_or_create(
                name=level_name,
                defaults={"order": 4 if level_name == "Terminale" else 5},
            )

            digest = hashlib.sha256(source.read_bytes()).hexdigest()
            duplicate = next(
                (
                    resource for resource in StudyResource.objects.exclude(file="")
                    if resource.file.path and Path(resource.file.path).exists()
                    and hashlib.sha256(Path(resource.file.path).read_bytes()).hexdigest() == digest
                ),
                None,
            )
            if duplicate:
                skipped += 1
                continue

            if not bundled.exists():
                if source != bundled:
                    shutil.copy2(source, bundled)

            resource = StudyResource.objects.create(
                title=title,
                resource_type=(
                    StudyResource.ResourceType.BAC_PAPER
                    if filename == "Bac tchad série D.pdf"
                    else resource_type
                ),
                source="Catalogue TchadExam",
                source_filename=filename,
                subject=subject,
                level=resource_level,
                description=description,
                page_count=page_count,
                bundled_file=f"papers/resources/{source.name}",
                is_published=True,
            )
            resource.series.set(
                series_by_name[series_name]
                for series_name in SERIES_ASSIGNMENTS.get(filename, ())
            )
            added += 1

        maths_subject = self.ensure_subject("Mathématiques")
        for filename, year in BAC_D_MATHS_PAPERS:
            bundled = Path(__file__).resolve().parents[4] / "static" / "papers" / "downloads" / filename
            if not bundled.exists():
                skipped += 1
                continue
            resource, created = StudyResource.objects.get_or_create(
                source_filename=filename,
                defaults={
                    "title": f"Mathématiques — Baccalauréat tchadien, série D {year}",
                    "resource_type": StudyResource.ResourceType.BAC_PAPER,
                    "source": "Catalogue TchadExam",
                    "subject": maths_subject,
                    "level": level,
                    "description": f"Sujet de mathématiques du baccalauréat tchadien, série D, session {year}.",
                    "publication_year": year,
                    "bundled_file": f"papers/downloads/{filename}",
                    "is_published": True,
                },
            )
            if not created:
                resource.title = f"Mathématiques — Baccalauréat tchadien, série D {year}"
                resource.resource_type = StudyResource.ResourceType.BAC_PAPER
                resource.subject = maths_subject
                resource.level = level
                resource.publication_year = year
                resource.bundled_file = f"papers/downloads/{filename}"
                resource.is_published = True
                resource.save(
                    update_fields=[
                        "title",
                        "resource_type",
                        "subject",
                        "level",
                        "publication_year",
                        "bundled_file",
                        "is_published",
                    ]
                )
            resource.series.set([series_by_name["D"]])
            added += int(created)
            skipped += int(not created)

        references = list(BAC_REFERENCES)
        for subject_name, series_names, label, slug_prefix, years in BAC_REFERENCE_GROUPS:
            for year in years:
                slug = f"{slug_prefix}-{year}"
                references.append(
                    (
                        f"{subject_name} — Bac Tchad {label} {year}",
                        subject_name,
                        series_names,
                        f"https://tchadeducation.com/download/{slug}/",
                    )
                )

        for title, subject_name, series_names, source_url in references:
            subject = self.ensure_subject(subject_name)
            year_match = re.search(r"\b(20\d{2})\b", title)
            external_pdf_url = PUBLIC_BAC_D_PDFS.get(
                (subject_name, int(year_match.group(1)))
                if year_match and "D" in series_names
                else None,
                "",
            )
            reference, created = StudyResource.objects.get_or_create(
                source_url=source_url,
                defaults={
                    "title": title,
                    "resource_type": StudyResource.ResourceType.BAC_PAPER,
                    "source": "Tchad Éducation",
                    "subject": subject,
                    "level": level,
                    "description": (
                        "Sujet du baccalauréat tchadien référencé sur le site source. "
                        "Les conditions d’accès et de téléchargement sont fixées par ce site."
                    ),
                    "external_pdf_url": external_pdf_url,
                    "is_published": True,
                },
            )
            if not created:
                reference.title = title
                reference.resource_type = StudyResource.ResourceType.BAC_PAPER
                reference.subject = subject
                reference.level = level
                reference.external_pdf_url = external_pdf_url
                reference.is_published = True
                reference.save(
                    update_fields=[
                        "title",
                        "resource_type",
                        "subject",
                        "level",
                        "external_pdf_url",
                        "is_published",
                    ]
                )
            reference.series.set(series_by_name[series_name] for series_name in series_names)
            added += int(created)
            skipped += int(not created)

        self.stdout.write(
            self.style.SUCCESS(
                f"{added} ressource(s) ajoutée(s), {skipped} déjà classée(s) ou ignorée(s)."
            )
        )

    @staticmethod
    def ensure_subject(name):
        known_slugs = {
            "Mathématiques": "mathematiques",
            "Physique-Chimie": "physique-chimie",
            "Biologie / SVT": "biologie-svt",
            "Histoire-Géographie": "histoire-geographie",
        }
        slug = known_slugs.get(name, slugify(name))
        subject, _ = Subject.objects.get_or_create(slug=slug, defaults={"name": name})
        return subject

    @staticmethod
    def ensure_series(name, level):
        series, _ = Series.objects.get_or_create(name=name, defaults={"level": level})
        if series.level_id != level.pk:
            series.level = level
            series.save(update_fields=["level"])
        return series
