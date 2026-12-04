"""Importe la banque de sujets (Bac, BEF) dans le catalogue des annales.

Les PDF déployés vivent dans static/papers/banque/ avec une copie de
l'inventaire. Le dossier Sujets/ n'est pas envoyé sur Vercel : lancer
``--sync`` en local pour recopier les fichiers depuis Sujets/ avant de
commiter, puis la commande sans option tourne au déploiement.
"""

import csv
import shutil
from pathlib import Path

from django.conf import settings
from django.core.management.base import BaseCommand, CommandError
from django.db import transaction

from apps.catalog.models import Country, Level, Series, Subject
from apps.exams.models import Exam, ExamPaper

BANK_STATIC_PREFIX = "papers/banque"
INVENTORY_NAME = "inventaire.csv"

# slug du dossier -> (slug en base, nom, nom anglais, nom arabe)
SUBJECTS = {
    "mathematiques": ("mathematiques", "Mathématiques", "Mathematics", "الرياضيات"),
    "francais": ("francais", "Français", "French language", "اللغة الفرنسية"),
    "anglais": ("anglais", "Anglais", "English", "اللغة الإنجليزية"),
    "philosophie": ("philosophie", "Philosophie", "Philosophy", "الفلسفة"),
    "svt": ("biologie-svt", "Biologie / SVT", "Biology / Life sciences", "علوم الحياة والأرض"),
    "physique-chimie": ("physique-chimie", "Physique-Chimie", "Physics and chemistry", "الفيزياء والكيمياء"),
    "histoire-geographie": (
        "histoire-geographie",
        "Histoire-Géographie",
        "History and geography",
        "التاريخ والجغرافيا",
    ),
    "histoire": ("histoire", "Histoire", "History", "التاريخ"),
    "geographie": ("geographie", "Géographie", "Geography", "الجغرافيا"),
}

LEVELS = {
    "baccalaureat": ("Terminale", "Baccalauréat", "Bac"),
    "bef": ("Troisième", "BEF", "BEF"),
}

PUBLISHED_STATUSES = {"sujet", "corrigé"}


def project_root():
    return Path(settings.BASE_DIR)


def bank_dir():
    return project_root() / "static" / BANK_STATIC_PREFIX


def parse_filename(filename):
    """``sujet_serie-c-d_2e-tour.pdf`` -> ("sujet", ["C", "D"], True)."""
    stem = filename.rsplit(".", 1)[0]
    parts = stem.split("_")
    kind = parts[0]
    series = []
    second_round = False
    for part in parts[1:]:
        if part.startswith("serie-"):
            series = [code.upper() for code in part[len("serie-"):].split("-")]
        elif part == "2e-tour":
            second_round = True
    return kind, series, second_round


class Command(BaseCommand):
    help = "Importe les sujets Bac et BEF de la banque (static/papers/banque) dans les annales."

    def add_arguments(self, parser):
        parser.add_argument(
            "--sync",
            action="store_true",
            help="Recopie d'abord les PDF et l'inventaire depuis Sujets/ vers static/papers/banque/.",
        )

    def handle(self, *args, **options):
        if options["sync"]:
            self.sync_from_sources()
        inventory = bank_dir() / INVENTORY_NAME
        if not inventory.exists():
            self.stdout.write(self.style.WARNING(f"Aucun inventaire trouvé ({inventory}) : import ignoré."))
            return
        with inventory.open(encoding="utf-8-sig", newline="") as handle:
            rows = list(csv.DictReader(handle))
        created, updated, missing = self.import_rows(rows)
        self.stdout.write(
            self.style.SUCCESS(
                f"Banque de sujets : {created} sujet(s) ajouté(s), {updated} déjà présent(s), "
                f"{missing} fichier(s) absent(s)."
            )
        )

    def sync_from_sources(self):
        source_root = project_root() / "Sujets"
        inventory = source_root / INVENTORY_NAME
        if not inventory.exists():
            raise CommandError(f"Inventaire introuvable : {inventory}")
        target_root = bank_dir()
        target_root.mkdir(parents=True, exist_ok=True)
        with inventory.open(encoding="utf-8-sig", newline="") as handle:
            rows = list(csv.DictReader(handle))
        copied = 0
        for row in rows:
            source = project_root() / row["document"]
            relative = Path(row["document"]).relative_to("Sujets")
            target = target_root / relative
            if not source.exists():
                continue
            target.parent.mkdir(parents=True, exist_ok=True)
            if not target.exists() or target.stat().st_size != source.stat().st_size:
                shutil.copy2(source, target)
                copied += 1
        shutil.copy2(inventory, target_root / INVENTORY_NAME)
        self.stdout.write(f"{copied} PDF recopié(s) vers {target_root}.")

    @transaction.atomic
    def import_rows(self, rows):
        country, _ = Country.objects.get_or_create(code="TD", defaults={"name": "Tchad"})
        created = updated = missing = 0
        sujets, corrections = [], []
        for row in rows:
            kind, _, _ = parse_filename(Path(row["document"]).name)
            (corrections if kind == "correction" else sujets).append(row)

        for row in sujets:
            result = self.import_paper(row, country)
            if result is None:
                missing += 1
            elif result:
                created += 1
            else:
                updated += 1
        for row in corrections:
            if not self.attach_correction(row):
                missing += 1
        return created, updated, missing

    def static_path(self, row):
        relative = Path(row["document"]).relative_to("Sujets").as_posix()
        return f"{BANK_STATIC_PREFIX}/{relative}"

    def ensure_subject(self, folder_slug):
        slug, name, name_en, name_ar = SUBJECTS.get(
            folder_slug, (folder_slug, folder_slug.replace("-", " ").title(), "", "")
        )
        subject, _ = Subject.objects.get_or_create(
            slug=slug, defaults={"name": name, "name_en": name_en, "name_ar": name_ar}
        )
        return subject

    def ensure_level(self, niveau):
        level_name = LEVELS[niveau][0]
        level, _ = Level.objects.get_or_create(name=level_name, defaults={"order": 4 if niveau == "baccalaureat" else 1})
        return level

    def ensure_exam(self, country, level, niveau, year, series_code):
        exam_label = LEVELS[niveau][1]
        series = None
        if series_code:
            series, _ = Series.objects.get_or_create(name=series_code, defaults={"level": level})
            title = f"{exam_label} Tchad — Série {series_code} ({year})"
        else:
            title = f"{exam_label} Tchad ({year})"
        exam, _ = Exam.objects.get_or_create(
            country=country,
            year=year,
            title=title,
            defaults={"level": level, "series": series, "is_published": True},
        )
        if not exam.is_published:
            exam.is_published = True
            exam.save(update_fields=["is_published"])
        return exam

    @staticmethod
    def paper_title(subject, niveau, series_code, year, second_round):
        label = LEVELS[niveau][2]
        target = f"{label} {series_code}" if series_code else label
        title = f"Sujet de {subject.name.lower()} — {target} Tchad {year}"
        if second_round:
            title += " (2e tour)"
        return title

    def import_paper(self, row, country):
        static_path = self.static_path(row)
        if not (project_root() / "static" / static_path).exists():
            return None
        niveau = row["niveau"]
        year = int(row["année"])
        _, series_codes, second_round = parse_filename(Path(row["document"]).name)
        level = self.ensure_level(niveau)
        subject = self.ensure_subject(row["matiere"])
        is_published = row["statut"] in PUBLISHED_STATUSES
        any_created = False
        # Un même sujet commun à plusieurs séries est rattaché à chacune
        # pour que le filtre par série le retrouve.
        for series_code in series_codes or [None]:
            exam = self.ensure_exam(country, level, niveau, year, series_code)
            title = self.paper_title(subject, niveau, series_code, year, second_round)
            paper, created = ExamPaper.objects.get_or_create(
                exam=exam,
                subject=subject,
                title=title,
                defaults={
                    "bundled_file": static_path,
                    "source_url": row["source"],
                    "is_published": is_published,
                },
            )
            if created:
                any_created = True
                continue
            # Un sujet déjà présent (import précédent ou ajout manuel) garde
            # son fichier téléversé ; on complète seulement ce qui manque.
            changed = []
            if not paper.file and not paper.bundled_file:
                paper.bundled_file = static_path
                changed.append("bundled_file")
            if not paper.source_url:
                paper.source_url = row["source"]
                changed.append("source_url")
            if changed:
                paper.save(update_fields=changed)
        return any_created

    def attach_correction(self, row):
        static_path = self.static_path(row)
        if not (project_root() / "static" / static_path).exists():
            return False
        niveau = row["niveau"]
        year = int(row["année"])
        _, series_codes, second_round = parse_filename(Path(row["document"]).name)
        subject = self.ensure_subject(row["matiere"])
        for series_code in series_codes or [None]:
            title = self.paper_title(subject, niveau, series_code, year, second_round)
            papers = ExamPaper.objects.filter(subject=subject, title=title, exam__year=year)
            for paper in papers:
                if not paper.correction and paper.bundled_correction != static_path:
                    paper.bundled_correction = static_path
                    paper.save(update_fields=["bundled_correction"])
        return True
