"""Charge les corrigés rédigés (Markdown) dans la base.

Les fichiers vivent dans corrections/ (exclu du dépôt public) avec la même
arborescence que la banque : corrections/baccalaureat/mathematiques/2023/sujet_serie-d.md
corrige static/papers/banque/baccalaureat/mathematiques/2023/sujet_serie-d.pdf.
Les sujets hors banque se placent sous corrections/papers/ avec leur chemin
complet : corrections/papers/downloads/x.md corrige static/papers/downloads/x.pdf.

Sans dossier corrections/ (cas du déploiement Vercel), la commande lit le paquet
chiffré data/corrections.enc avec la clé CORRECTIONS_KEY (voir pack_corrections).
"""

from pathlib import Path

from django.conf import settings
from django.core.management.base import BaseCommand

from apps.exams import corrections_bundle as bundle
from apps.exams.models import ExamPaper

from .import_banque_sujets import BANK_STATIC_PREFIX


def bundled_file_for(relative):
    relative = Path(relative)
    if relative.parts[0] == "papers":
        # Sujets hors banque : corrections/papers/downloads/x.md -> papers/downloads/x.pdf
        return relative.with_suffix(".pdf").as_posix()
    return f"{BANK_STATIC_PREFIX}/{relative.with_suffix('.pdf').as_posix()}"


class Command(BaseCommand):
    help = "Importe les corrigés (dossier corrections/ ou paquet chiffré) et les rend payants."

    def add_arguments(self, parser):
        parser.add_argument("--dir", default=str(Path(settings.BASE_DIR) / "corrections"))
        parser.add_argument("--free", action="store_true", help="Ne pas rendre les corrigés payants.")

    def load_items(self, root):
        if root.exists():
            return bundle.read_directory(root), f"dossier {root}"
        if not bundle.BUNDLE_PATH.exists():
            return None, "aucun dossier corrections/ ni paquet chiffré"
        key = bundle.get_key()
        if not key:
            return None, "CORRECTIONS_KEY absente : le paquet data/corrections.enc ne peut pas être déchiffré"
        try:
            return bundle.unpack(bundle.BUNDLE_PATH.read_bytes(), key), "paquet chiffré"
        except bundle.BundleError as exc:
            return None, str(exc)

    def handle(self, *args, **options):
        items, source = self.load_items(Path(options["dir"]))
        if items is None:
            # Ne bloque pas le déploiement : le site fonctionne sans corrigés.
            self.stdout.write(self.style.WARNING(f"Aucun corrigé importé : {source}."))
            return
        updated = orphans = 0
        for relative, text in sorted(items.items()):
            papers = ExamPaper.objects.filter(bundled_file=bundled_file_for(relative))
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
        self.stdout.write(self.style.SUCCESS(
            f"{len(items)} corrigé(s) lus ({source}) : {updated} sujet(s) mis à jour, {orphans} corrigé(s) sans sujet."
        ))
