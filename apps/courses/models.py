from django.conf import settings
from django.db import models
from django.templatetags.static import static
from django.urls import reverse

from apps.core.models import TimeStampedModel
from apps.core.validators import validate_upload


class CourseCategory(TimeStampedModel):
    name = models.CharField("nom", max_length=100, unique=True)
    slug = models.SlugField(unique=True)

    class Meta:
        ordering = ["name"]
        verbose_name = "catégorie de formation"
        verbose_name_plural = "catégories de formation"

    def __str__(self):
        return self.name


class Course(TimeStampedModel):
    class Status(models.TextChoices):
        DRAFT = "draft", "Brouillon"
        PUBLISHED = "published", "Publié"

    title = models.CharField("titre", max_length=200)
    slug = models.SlugField(unique=True)
    category = models.ForeignKey(CourseCategory, on_delete=models.PROTECT, related_name="courses")
    instructor = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.PROTECT, related_name="courses_taught"
    )
    summary = models.CharField("résumé", max_length=280)
    description = models.TextField("description")
    cover = models.ImageField("image de couverture", upload_to="courses/covers/", blank=True)
    price = models.DecimalField("prix (XAF)", max_digits=10, decimal_places=0, default=0)
    external_url = models.URLField(
        "lien d'achat externe",
        blank=True,
        help_text="Page de vente du produit (ex. boutique Maketou). Affiche un bouton « Acheter ».",
    )
    status = models.CharField("statut", max_length=12, choices=Status.choices, default=Status.DRAFT)

    class Meta:
        ordering = ["title"]

    def __str__(self):
        return self.title

    def get_absolute_url(self):
        return reverse("courses:detail", kwargs={"slug": self.slug})

    @property
    def cover_src(self):
        """Couverture importée, sinon visuel statique des formations vendues sur Maketou."""
        if self.cover:
            return self.cover.url
        if self.external_url:
            # ?v= : force le rechargement quand les visuels sont régénérés.
            return static(f"img/formations/{self.slug}.png") + "?v=3"
        return ""


class Module(TimeStampedModel):
    course = models.ForeignKey(Course, on_delete=models.CASCADE, related_name="modules")
    title = models.CharField("titre", max_length=180)
    order = models.PositiveSmallIntegerField("ordre", default=0)

    class Meta:
        ordering = ["order", "id"]

    def __str__(self):
        return self.title


class Lesson(TimeStampedModel):
    module = models.ForeignKey(Module, on_delete=models.CASCADE, related_name="lessons")
    title = models.CharField("titre", max_length=180)
    content = models.TextField("contenu", blank=True)
    video_url = models.URLField("vidéo", blank=True)
    resource = models.FileField(
        "document", upload_to="courses/files/", blank=True, validators=[validate_upload(50)]
    )
    duration_minutes = models.PositiveSmallIntegerField("durée (minutes)", default=0)
    order = models.PositiveSmallIntegerField("ordre", default=0)
    is_preview = models.BooleanField("aperçu gratuit", default=False)

    class Meta:
        ordering = ["order", "id"]

    def __str__(self):
        return self.title
