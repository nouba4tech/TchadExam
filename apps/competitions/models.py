from django.db import models
from django.utils.translation import gettext_lazy as _

from apps.catalog.models import Country, Level, Subject
from apps.core.models import TimeStampedModel
from apps.core.validators import validate_upload


class Organization(TimeStampedModel):
    name = models.CharField("organisme", max_length=160, unique=True)
    website = models.URLField("site web", blank=True)

    def __str__(self):
        return self.name


class Competition(TimeStampedModel):
    class Scope(models.TextChoices):
        NATIONAL = "national", _("National")
        INTERNATIONAL = "international", _("International")

    title = models.CharField("titre", max_length=200)
    organization = models.ForeignKey(Organization, on_delete=models.PROTECT, related_name="competitions")
    scope = models.CharField("catégorie", max_length=20, choices=Scope.choices, default=Scope.NATIONAL)
    country = models.ForeignKey(
        Country, on_delete=models.PROTECT, related_name="competitions", null=True, blank=True
    )
    level = models.ForeignKey(
        Level, on_delete=models.PROTECT, related_name="competitions", null=True, blank=True
    )
    year = models.PositiveSmallIntegerField("année", null=True, blank=True)
    fields_of_study = models.TextField("filières", blank=True)
    age_conditions = models.TextField("conditions d'âge", blank=True)
    application_fee_min = models.PositiveIntegerField("frais minimum (FCFA)", null=True, blank=True)
    application_fee_max = models.PositiveIntegerField("frais maximum (FCFA)", null=True, blank=True)
    official_notice_url = models.URLField("avis officiel", blank=True)
    description = models.TextField("description", blank=True)
    is_published = models.BooleanField("publié", default=False)

    class Meta:
        ordering = ["-year", "title"]

    def __str__(self):
        return f"{self.title} ({self.year})" if self.year else self.title


class CompetitionPaper(TimeStampedModel):
    competition = models.ForeignKey(Competition, on_delete=models.CASCADE, related_name="papers")
    subject = models.ForeignKey(Subject, on_delete=models.PROTECT)
    title = models.CharField("titre", max_length=200)
    file = models.FileField("document PDF", upload_to="competitions/%Y/", blank=True, validators=[validate_upload(30)])
    correction = models.FileField(
        "corrigé PDF", upload_to="competition_corrections/%Y/", blank=True, validators=[validate_upload(30)]
    )
    # Documents intégrés au site (static/papers/concours/...), servis directement par Vercel.
    bundled_file = models.CharField("document intégré", max_length=255, blank=True)
    bundled_correction = models.CharField("corrigé intégré", max_length=255, blank=True)
    cover = models.CharField("couverture (chemin static)", max_length=255, blank=True)
    section = models.CharField("rubrique", max_length=120, blank=True, help_text="Ex. ISE option Économie.")
    order = models.PositiveSmallIntegerField("ordre", default=0)
    is_published = models.BooleanField("publié", default=False)

    class Meta:
        ordering = ["order", "id"]

    def __str__(self):
        return self.title

    @property
    def has_document(self):
        return bool(self.file or self.bundled_file)

    @property
    def has_correction(self):
        return bool(self.correction or self.bundled_correction)
