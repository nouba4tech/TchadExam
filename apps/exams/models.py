from django.db import models
from django.urls import reverse
from django.utils.translation import gettext_lazy as _, get_language

from apps.catalog.models import Country, Level, Series, Subject
from apps.core.models import TimeStampedModel
from apps.core.validators import validate_upload


class Exam(TimeStampedModel):
    title = models.CharField("titre", max_length=200)
    country = models.ForeignKey(Country, on_delete=models.PROTECT, related_name="exams")
    level = models.ForeignKey(Level, on_delete=models.PROTECT, related_name="exams")
    series = models.ForeignKey(Series, on_delete=models.SET_NULL, null=True, blank=True)
    year = models.PositiveSmallIntegerField("année")
    description = models.TextField("description", blank=True)
    is_published = models.BooleanField("publié", default=False)

    class Meta:
        ordering = ["-year", "title"]
        indexes = [models.Index(fields=["is_published", "year"])]

    def __str__(self):
        return f"{self.title} ({self.year})"


class ExamPaper(TimeStampedModel):
    exam = models.ForeignKey(Exam, on_delete=models.CASCADE, related_name="papers")
    subject = models.ForeignKey(Subject, on_delete=models.PROTECT, related_name="exam_papers")
    title = models.CharField("titre", max_length=200)
    file = models.FileField(
        "sujet PDF", upload_to="subjects/%Y/", blank=True, validators=[validate_upload(30)]
    )
    bundled_file = models.CharField(
        "fichier statique",
        max_length=255,
        blank=True,
        help_text="Chemin relatif sous static/, pour un PDF intégré au déploiement.",
    )
    correction = models.FileField(
        "corrigé PDF", upload_to="corrections/%Y/", blank=True, validators=[validate_upload(30)]
    )
    bundled_correction = models.CharField(
        "corrigé statique",
        max_length=255,
        blank=True,
        help_text="Chemin relatif sous static/, pour un corrigé intégré au déploiement.",
    )
    source_url = models.URLField("lien vers la source", blank=True)
    correction_text = models.TextField(
        "corrigé rédigé (Markdown)",
        blank=True,
        help_text="Corrigé affiché sur le site, réservé aux acheteurs. Formules entre $…$ ou $$…$$.",
    )
    correction_reviewed = models.BooleanField(
        "corrigé relu par un enseignant",
        default=False,
        help_text="À cocher une fois le corrigé rédigé vérifié par un enseignant.",
    )
    correction_is_premium = models.BooleanField(
        "corrigé réservé aux abonnés",
        default=False,
        help_text="Le sujet reste gratuit ; seul le corrigé demande un abonnement actif.",
    )
    download_count = models.PositiveIntegerField("téléchargements", default=0)
    is_published = models.BooleanField("publié", default=False)

    class Meta:
        ordering = ["subject__name", "title"]

    def __str__(self):
        return self.title

    def get_absolute_url(self):
        return reverse("exams:paper_detail", kwargs={"pk": self.pk})

    @property
    def has_written_correction(self):
        return bool(self.correction_text.strip())

    def sibling_papers(self):
        """Même sujet rattaché à plusieurs séries (A4 et AB, C et D…)."""
        if not self.bundled_file:
            return ExamPaper.objects.filter(pk=self.pk)
        return ExamPaper.objects.filter(bundled_file=self.bundled_file)


class StudyResource(TimeStampedModel):
    class ResourceType(models.TextChoices):
        BAC_PAPER = "bac_paper", _("Sujet du baccalauréat")
        STUDY_GUIDE = "study_guide", _("Manuel de révision")
        COURSE_NOTES = "course_notes", _("Cours")
        EXERCISES = "exercises", _("Livre d’exercices")
        OTHER = "other", _("Autre ressource")

    title = models.CharField("titre", max_length=200)
    resource_type = models.CharField(
        "type de document", max_length=20, choices=ResourceType.choices, default=ResourceType.OTHER
    )
    source = models.CharField("collection ou éditeur", max_length=160, blank=True)
    source_filename = models.CharField("nom du fichier source", max_length=255, blank=True)
    subject = models.ForeignKey(Subject, on_delete=models.PROTECT, related_name="study_resources")
    level = models.ForeignKey(Level, on_delete=models.PROTECT, related_name="study_resources")
    series = models.ManyToManyField(Series, blank=True, related_name="study_resources")
    description = models.TextField("description", blank=True)
    description_en = models.TextField("description en anglais", blank=True)
    description_ar = models.TextField("description en arabe", blank=True)
    page_count = models.PositiveSmallIntegerField("nombre de pages", null=True, blank=True)
    publication_year = models.PositiveSmallIntegerField("année de publication", null=True, blank=True)
    cover_image = models.ImageField(
        "couverture du document",
        upload_to="resource_covers/%Y/",
        blank=True,
        validators=[validate_upload(5, (".jpg", ".jpeg", ".png", ".webp"))],
        help_text="Image JPG, PNG ou WEBP (5 Mo maximum), de préférence au format paysage.",
    )
    file = models.FileField(
        "document PDF", upload_to="study_resources/%Y/", blank=True, validators=[validate_upload(30)]
    )
    bundled_file = models.CharField(
        "fichier statique",
        max_length=255,
        blank=True,
        help_text="Chemin relatif sous static/, pour un PDF intégré au déploiement.",
    )
    source_url = models.URLField("lien vers la source", blank=True)
    external_pdf_url = models.URLField("lien direct vers le sujet PDF", blank=True)
    is_published = models.BooleanField("visible dans le catalogue", default=False)
    is_premium = models.BooleanField(
        "réservé aux abonnés",
        default=False,
        help_text="La fiche reste visible ; l’aperçu et le téléchargement demandent un abonnement actif.",
    )

    class Meta:
        ordering = ["subject__name", "level__order", "title"]
        indexes = [models.Index(fields=["is_published", "resource_type"])]
        verbose_name = "ressource documentaire"
        verbose_name_plural = "ressources documentaires"

    def __str__(self):
        return self.title

    @property
    def localized_description(self):
        language = (get_language() or "fr").split("-")[0]
        return getattr(self, f"description_{language}", "") or self.description

    def get_absolute_url(self):
        return reverse("exams:resource_detail", kwargs={"pk": self.pk})
