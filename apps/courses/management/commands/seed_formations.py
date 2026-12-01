import json
import re
from pathlib import Path

from django.conf import settings
from django.contrib.auth import get_user_model
from django.core.management.base import BaseCommand, CommandError
from django.db import transaction
from django.utils.text import slugify

from apps.courses.models import Course, CourseCategory, Lesson, Module

DEFAULT_INSTRUCTOR = "noubasra"
BOUTIQUE_MAKETOU ="https://noubasra-samuel.mymaketou.shop/fr"
CATALOGUE = Path(settings.BASE_DIR) / "produits" / "formations" / "catalogue.json"


def plain(markdown_text, limit=1800):
    """Texte d'aperçu lisible sans syntaxe Markdown."""
    t = re.sub(r"```.*?```", "", markdown_text, flags=re.S)
    t = re.sub(r"\*\*([^*]+)\*\*", r"\1", t)
    t = re.sub(r"(?<!\w)\*([^*\n]+)\*", r"\1", t)
    t = re.sub(r"`([^`]+)`", r"\1", t)
    t = re.sub(r"^\s*>\s?", "", t, flags=re.M)
    t = re.sub(r"^\s*[-*]\s+", "• ", t, flags=re.M)
    t = re.sub(r"\n{3,}", "\n\n", t).strip()
    return t if len(t) <= limit else t[:limit].rsplit(" ", 1)[0] + "…"


class Command(BaseCommand):
    help = (
        "Importe ou met à jour les formations décrites dans produits/formations/catalogue.json "
        "(généré par produits/formations/_outils/build.py) : catégories, formations publiées, "
        "modules, leçons, couverture et lien d'achat Maketou."
    )

    def add_arguments(self, parser):
        parser.add_argument("--instructor", help="Nom d'utilisateur du formateur (défaut : premier superutilisateur).")
        parser.add_argument("--create-instructor", action="store_true",
                            help="Créer le compte formateur --instructor s'il n'existe pas.")
        parser.add_argument("--catalogue", default=str(CATALOGUE))
        parser.add_argument("--draft", action="store_true", help="Créer les formations en brouillon.")

    @transaction.atomic
    def handle(self, *args, **opts):
        path = Path(opts["catalogue"])
        if not path.exists():
            raise CommandError(f"Catalogue introuvable : {path}. Lancez d'abord build.py.")
        catalogue = json.loads(path.read_text("utf-8"))

        User = get_user_model()
        if opts["instructor"]:
            instructor = User.objects.filter(username=opts["instructor"]).first()
        else:
            instructor = User.objects.filter(is_superuser=True).order_by("id").first()
        if instructor is None and not opts["instructor"]:
            # Pas de superutilisateur : compte formateur par défaut (utilisé au build Vercel).
            opts["instructor"], opts["create_instructor"] = DEFAULT_INSTRUCTOR, True
            instructor = User.objects.filter(username=DEFAULT_INSTRUCTOR).first()
        if instructor is None and opts["instructor"] and opts["create_instructor"]:
            instructor = User(username=opts["instructor"], first_name="Samuel", last_name="Noubasra")
            instructor.set_unusable_password()
            instructor.save()
            self.stdout.write(f"Formateur « {instructor.username} » créé (sans mot de passe utilisable).")
        if instructor is None:
            raise CommandError(
                "Aucun formateur : créez un superutilisateur, ou passez --instructor <nom> "
                "(avec --create-instructor pour le créer)."
            )

        status = Course.Status.DRAFT if opts["draft"] else Course.Status.PUBLISHED
        for item in catalogue:
            category, _ = CourseCategory.objects.get_or_create(
                slug=slugify(item["categorie"]), defaults={"name": item["categorie"]}
            )
            course, created = Course.objects.update_or_create(
                slug=item["slug"],
                defaults={
                    "title": item["titre"],
                    "category": category,
                    "instructor": instructor,
                    "summary": item["resume"][:280],
                    "description": item["description"],
                    "price": item["prix"],
                    "external_url": item.get("lien_maketou") or BOUTIQUE_MAKETOU,
                    "status": status,
                },
            )
            # Mise à jour en place (clé : ordre) pour conserver la progression des élèves
            # et les quiz rattachés aux leçons existantes.
            first = True
            for m_order, mod in enumerate(item["modules"], 1):
                module, _ = Module.objects.update_or_create(
                    course=course, order=m_order, defaults={"title": mod["titre"][:180]}
                )
                for l_order, les in enumerate(mod["lecons"], 1):
                    Lesson.objects.update_or_create(
                        module=module,
                        order=l_order,
                        defaults={
                            "title": les["titre"][:180],
                            "content": plain(les["apercu"]) if first else "",
                            "duration_minutes": les["duree_minutes"],
                            "is_preview": first,
                        },
                    )
                    first = False
                module.lessons.filter(order__gt=len(mod["lecons"])).delete()
            course.modules.filter(order__gt=len(item["modules"])).delete()
            verb = "créée" if created else "mise à jour"
            self.stdout.write(f"{course.title} : {verb}")
        self.stdout.write(self.style.SUCCESS(f"{len(catalogue)} formations importées."))
