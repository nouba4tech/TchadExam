"""Charge les corrigés rédigés (Markdown) dans la base.

Les fichiers vivent dans corrections/ (exclu du dépôt public) avec la même
arborescence que la banque : corrections/baccalaureat/mathematiques/2023/sujet_serie-d.md
corrige static/papers/banque/baccalaureat/mathematiques/2023/sujet_serie-d.pdf.
Les sujets hors banque se placent sous corrections/papers/ avec leur chemin
complet : corrections/papers/downloads/x.md corrige static/papers/downloads/x.pdf.
"""

from pathlib import Path

from django.conf import settings
from django.core.management.base import BaseCommand

from apps.exams.models import ExamPaper

from .import_banque_sujets import BANK_STATIC_PREFIX


class Command(BaseCommand):
    help = "Importe les corrigés rédigés de corrections/ et les rend payants."

    def add_arguments(self, parser):
        parser.add_argument("--dir", default=str(Path(settings.BASE_DIR) / "corrections"))
        parser.add_argument("--free", action="store_true", help="Ne pas rendre les corrigés payants.")

    def handle(self, *args, **options):
        root = Path(options["dir"])
        if not root.exists():
            self.stdout.write(self.style.WARNING(f"Dossier {root} absent : aucun corrigé importé."))
            return
        updated = orphans = 0
        for path in sorted(root.rglob("*.md")):
            relative = path.relative_to(root)
            if relative.parts[0].startswith("_"):
                continue
            if relative.parts[0] == "papers":
                # Sujets hors banque : corrections/papers/downloads/x.md -> papers/downloads/x.pdf
                bundled = relative.with_suffix(".pdf").as_posix()
            else:
                bundled = f"{BANK_STATIC_PREFIX}/{relative.with_suffix('.pdf').as_posix()}"
            text = path.read_text(encoding="utf-8").strip()
            papers = ExamPaper.objects.filter(bundled_file=bundled)
            if not papers.exists():
                orphans += 1
                self.stdout.write(self.style.WARNING(f"Aucun sujet pour {relative}"))
                continue
            for paper in papers:
                fields = []
                if paper.correction_text != text:
                    paper.correction_text = text
                    paper.correction_reviewed = False
                    fields += ["correction_text", "correction_reviewed"]
                if not options["free"] and not paper.correction_is_premium:
                    paper.correction_is_premium = True
                    fields.append("correction_is_premium")
                if fields:
                    paper.save(update_fields=fields)
                    updated += 1
        self.stdout.write(self.style.SUCCESS(f"{updated} sujet(s) mis à jour, {orphans} corrigé(s) sans sujet."))
