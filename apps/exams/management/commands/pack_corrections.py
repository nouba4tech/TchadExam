"""Chiffre corrections/ dans data/corrections.enc (à committer).

À relancer après chaque modification d'un corrigé, puis committer
data/corrections.enc. La clé est lue dans CORRECTIONS_KEY ou dans
.corrections.key (créé au premier lancement, jamais committé).
"""

from pathlib import Path

from django.conf import settings
from django.core.management.base import BaseCommand, CommandError

from apps.exams import corrections_bundle as bundle


class Command(BaseCommand):
    help = "Chiffre les corrigés de corrections/ dans data/corrections.enc."

    def add_arguments(self, parser):
        parser.add_argument("--dir", default=str(Path(settings.BASE_DIR) / "corrections"))

    def handle(self, *args, **options):
        root = Path(options["dir"])
        if not root.exists():
            raise CommandError(f"Dossier {root} absent.")
        items = bundle.read_directory(root)
        if not items:
            raise CommandError("Aucun corrigé à chiffrer.")
        key = bundle.get_key(create=True)
        bundle.BUNDLE_PATH.parent.mkdir(parents=True, exist_ok=True)
        bundle.BUNDLE_PATH.write_bytes(bundle.pack(items, key))
        # Contrôle : le paquet se relit avec la même clé.
        assert bundle.unpack(bundle.BUNDLE_PATH.read_bytes(), key) == items
        size = bundle.BUNDLE_PATH.stat().st_size // 1024
        self.stdout.write(self.style.SUCCESS(f"{len(items)} corrigé(s) chiffré(s) dans {bundle.BUNDLE_PATH} ({size} Ko)."))
