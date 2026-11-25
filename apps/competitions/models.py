from django.db import models

from apps.catalog.models import Country, Level, Subject
from apps.core.models import TimeStampedModel
from apps.core.validators import validate_upload


class Organization(TimeStampedModel):
    name = models.CharField("organisme", max_length=160, unique=True)
    website = models.URLField("site web", blank=True)

    def __str__(self):
        return self.name


class Competition(TimeStampedModel):
    title = models.CharField("titre", max_length=200)
    organization = models.ForeignKey(Organization, on_delete=models.PROTECT, related_name="competitions")
    country = models.ForeignKey(Country, on_delete=models.PROTECT, related_name="competitions")
    level = models.ForeignKey(Level, on_delete=models.PROTECT, related_name="competitions")
    year = models.PositiveSmallIntegerField("année")
    description = models.TextField("description", blank=True)
    is_published = models.BooleanField("publié", default=False)

    class Meta:
        ordering = ["-year", "title"]

    def __str__(self):
        return f"{self.title} ({self.year})"


class CompetitionPaper(TimeStampedModel):
    competition = models.ForeignKey(Competition, on_delete=models.CASCADE, related_name="papers")
    subject = models.ForeignKey(Subject, on_delete=models.PROTECT)
    title = models.CharField("titre", max_length=200)
    file = models.FileField("document PDF", upload_to="competitions/%Y/", validators=[validate_upload(30)])
    is_published = models.BooleanField("publié", default=False)

    def __str__(self):
        return self.title
