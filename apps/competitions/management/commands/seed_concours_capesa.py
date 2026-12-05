"""Publie le concours CAPESA (ISE Économie, ISE Mathématiques, ISE cycle long / AS).

Documents officiels téléchargés sur https://capesa.ensai.fr/annales/ et intégrés
au site (static/papers/concours/capesa/). Idempotent : relancé à chaque déploiement.
"""

from django.core.management.base import BaseCommand

from apps.catalog.models import Subject
from apps.competitions.capesa import documents
from apps.competitions.models import Competition, CompetitionPaper, Organization

TITLE = "CAPESA — Concours des écoles africaines de statistique"
DESCRIPTION = (
    "Concours communs de recrutement d'ingénieurs statisticiens économistes (ISE) et d'analystes "
    "statisticiens (AS) de l'ENSEA (Abidjan), de l'ENSAE (Dakar), de l'ISSEA (Yaoundé) et de l'ENEAM "
    "(Cotonou), organisés avec le CAPESA. Sujets officiels, corrigés, rapports du jury et brochures. "
    "Source : capesa.ensai.fr."
)


class Command(BaseCommand):
    help = "Publie le concours CAPESA et tous ses documents officiels."

    def handle(self, *args, **options):
        subjects = {
            "eco": Subject.objects.get_or_create(
                slug="economie", defaults={"name": "Économie", "name_en": "Economics", "name_ar": "الاقتصاد"}
            )[0],
        }
        maths = Subject.objects.get_or_create(slug="mathematiques", defaults={"name": "Mathématiques"})[0]
        subjects["maths"] = subjects["cl-as"] = maths
        organization, _ = Organization.objects.get_or_create(name="CAPESA")
        organization.website = "https://capesa.ensai.fr/"
        organization.save(update_fields=["website"])

        # Anciennes fiches remplacées par celle-ci (doublons vides et ancienne fiche ISE seule).
        Competition.objects.filter(title="Concours ISE — option Économie").delete()
        Organization.objects.filter(name="ENSEA · ENSAE · ISSEA · ENEAM", competitions__isnull=True).delete()
        Competition.objects.filter(title="Concours ISSEA / ENSAE / ENSEA", papers__isnull=True).update(is_published=False)

        competition = (
            Competition.objects.filter(title="Concours commun des écoles de statistique africaines (CAPESA)").first()
            or Competition.objects.filter(title=TITLE).first()
            or Competition(title=TITLE)
        )
        competition.title = TITLE
        competition.organization = organization
        competition.scope = Competition.Scope.INTERNATIONAL
        competition.year = 2027
        competition.fields_of_study = "Statistique, économie, économétrie, mathématiques appliquées"
        competition.official_notice_url = "https://capesa.ensai.fr/informations/"
        competition.description = DESCRIPTION
        competition.is_published = True
        competition.save()

        kept = []
        for doc in documents():
            paper, _ = CompetitionPaper.objects.update_or_create(
                competition=competition,
                bundled_file=doc["file"],
                defaults={
                    "subject": subjects[doc["key"]],
                    "title": doc["title"],
                    "section": doc["section"],
                    "bundled_correction": doc["correction"],
                    "cover": doc["cover"],
                    "order": doc["order"],
                    "is_published": True,
                },
            )
            kept.append(paper.pk)
        competition.papers.filter(bundled_file__startswith="papers/concours/").exclude(pk__in=kept).delete()
        self.stdout.write(self.style.SUCCESS(f"CAPESA : {len(kept)} document(s) publiés."))
