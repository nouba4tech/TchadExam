"""Publie tous les concours dont les documents sont intégrés au site.

Chaque concours a un catalogue (apps/competitions/<nom>.py) avec une fonction
documents(). Les PDF sont dans static/papers/concours/<nom>/ et les couvertures,
générées par scripts/couvertures_concours.py, dans static/img/concours/<nom>/.
Idempotent : relancé à chaque déploiement.
"""

from django.core.management.base import BaseCommand

from apps.catalog.models import Subject
from apps.competitions import capesa, eamac
from apps.competitions.models import Competition, CompetitionPaper, Organization

SUBJECTS = {
    "eco": ("economie", "Économie"),
    "maths": ("mathematiques", "Mathématiques"),
    "cl-as": ("mathematiques", "Mathématiques"),
    "physique": ("sciences-physiques", "Sciences physiques"),
    "francais": ("francais", "Français"),
    "anglais": ("anglais", "Anglais"),
}

CATALOGS = [
    {
        "module": capesa,
        "title": "CAPESA — Concours des écoles africaines de statistique",
        "former_titles": ["Concours commun des écoles de statistique africaines (CAPESA)"],
        "organization": ("CAPESA", "https://capesa.ensai.fr/"),
        "year": 2027,
        "fields": "Statistique, économie, économétrie, mathématiques appliquées",
        "notice": "https://capesa.ensai.fr/informations/",
        "description": (
            "Concours communs de recrutement d'ingénieurs statisticiens économistes (ISE) et d'analystes "
            "statisticiens (AS) de l'ENSEA (Abidjan), de l'ENSAE (Dakar), de l'ISSEA (Yaoundé) et de l'ENEAM "
            "(Cotonou), organisés avec le CAPESA. Sujets officiels, corrigés, rapports du jury et brochures."
        ),
    },
    {
        "module": eamac,
        "title": "EAMAC — École Africaine de la Météorologie et de l'Aviation Civile",
        "former_titles": ["Concours d'entrée à l'EAMAC"],
        "organization": ("EAMAC", "https://www.eamac.ne/"),
        "year": None,
        "fields": "Navigation aérienne, contrôle aérien, météorologie, électronique",
        "notice": "https://www.eamac.ne/",
        "description": (
            "Concours d'entrée à l'EAMAC (Niamey), centre de formation de l'ASECNA : cycles ingénieur, "
            "contrôleur de la circulation aérienne et technicien / technicien supérieur. Épreuves de "
            "mathématiques, physique, français et anglais des sessions précédentes (sans corrigés publiés)."
        ),
    },
]


class Command(BaseCommand):
    help = "Publie les concours intégrés au site (CAPESA, EAMAC…) et tous leurs documents."

    def handle(self, *args, **options):
        # Anciennes fiches remplacées (fiche ISE seule, doublon vide).
        Competition.objects.filter(title="Concours ISE — option Économie").delete()
        Organization.objects.filter(name="ENSEA · ENSAE · ISSEA · ENEAM", competitions__isnull=True).delete()
        Competition.objects.filter(title="Concours ISSEA / ENSAE / ENSEA", papers__isnull=True).update(is_published=False)

        for spec in CATALOGS:
            count = self.publish(spec)
            self.stdout.write(self.style.SUCCESS(f"{spec['title']} : {count} document(s) publiés."))

    def subject(self, key):
        slug, name = SUBJECTS[key]
        return Subject.objects.get_or_create(slug=slug, defaults={"name": name})[0]

    def publish(self, spec):
        name, website = spec["organization"]
        organization, _ = Organization.objects.get_or_create(name=name)
        if organization.website != website:
            organization.website = website
            organization.save(update_fields=["website"])

        competition = None
        for title in [spec["title"], *spec["former_titles"]]:
            competition = Competition.objects.filter(title=title).first()
            if competition:
                break
        competition = competition or Competition()
        competition.title = spec["title"]
        competition.organization = organization
        competition.scope = Competition.Scope.INTERNATIONAL
        competition.year = spec["year"]
        competition.fields_of_study = spec["fields"]
        competition.official_notice_url = spec["notice"]
        competition.description = spec["description"]
        competition.is_published = True
        competition.save()

        kept = []
        for doc in spec["module"].documents():
            paper, _ = CompetitionPaper.objects.update_or_create(
                competition=competition,
                bundled_file=doc["file"],
                defaults={
                    "subject": self.subject(doc["key"]),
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
        return len(kept)
