"""Publie le concours ISE option Économie avec ses documents officiels.

Les PDF sont intégrés au site (static/papers/concours/ise-eco/) et les couvertures
générées par scripts/couvertures_concours.py (static/img/concours/ise-eco/).
La commande est idempotente : elle peut être relancée à chaque déploiement.
"""

from django.core.management.base import BaseCommand

from apps.catalog.models import Subject
from apps.competitions.models import Competition, CompetitionPaper, Organization

PDF = "papers/concours/ise-eco"
IMG = "img/concours/ise-eco"

DESCRIPTION = (
    "Concours de recrutement d'élèves ingénieurs statisticiens économistes (ISE), option Économie, "
    "commun à l'ENSEA (Abidjan), l'ENSAE (Dakar), l'ISSEA (Yaoundé) et l'ENEAM (Cotonou). "
    "Sujets officiels des épreuves écrites, corrigés, rapports du jury et brochure d'information."
)

# (ordre, titre, document, corrigé, couverture)
PAPERS = [
    (1, "Session 2026 — sujets et corrigés", "2026-sujets.pdf", "2026-corriges.pdf", "2026.png"),
    (2, "Session 2025 — sujets et corrigés", "2025-sujets.pdf", "2025-corriges.pdf", "2025.png"),
    (3, "Session 2024 — sujets et corrigés", "2024-sujets.pdf", "2024-corriges.pdf", "2024.png"),
    (4, "Session 2023 — sujets et corrigés", "2023-sujets.pdf", "2023-corriges.pdf", "2023.png"),
    (5, "Remarques et recommandations du jury — 2025", "rapport-jury-2025.pdf", "", "rapport-jury-2025.png"),
    (6, "Remarques et recommandations du jury — 2024", "rapport-jury-2024.pdf", "", "rapport-jury-2024.png"),
    (7, "Brochure officielle du concours 2027", "brochure-concours-2027.pdf", "", "brochure-2027.png"),
]


class Command(BaseCommand):
    help = "Publie le concours ISE option Économie et ses documents officiels."

    def handle(self, *args, **options):
        subject, _ = Subject.objects.get_or_create(
            slug="economie", defaults={"name": "Économie", "name_en": "Economics", "name_ar": "الاقتصاد"}
        )
        organization, _ = Organization.objects.get_or_create(name="ENSEA · ENSAE · ISSEA · ENEAM")
        competition, _ = Competition.objects.update_or_create(
            title="Concours ISE — option Économie",
            defaults={
                "organization": organization,
                "scope": Competition.Scope.INTERNATIONAL,
                "year": 2027,
                "fields_of_study": "Statistique, économie, économétrie",
                "description": DESCRIPTION,
                "is_published": True,
            },
        )
        for order, title, document, correction, cover in PAPERS:
            CompetitionPaper.objects.update_or_create(
                competition=competition,
                bundled_file=f"{PDF}/{document}",
                defaults={
                    "subject": subject,
                    "title": title,
                    "bundled_correction": f"{PDF}/{correction}" if correction else "",
                    "cover": f"{IMG}/{cover}",
                    "order": order,
                    "is_published": True,
                },
            )
        self.stdout.write(self.style.SUCCESS(f"Concours ISE option Économie : {len(PAPERS)} document(s) publiés."))
