from django.db import models
from django.utils.translation import get_language

from apps.core.models import TimeStampedModel


class Country(TimeStampedModel):
    name = models.CharField("nom", max_length=100, unique=True)
    code = models.CharField("code ISO", max_length=2, unique=True)

    class Meta:
        ordering = ["name"]
        verbose_name = "pays"
        verbose_name_plural = "pays"

    def __str__(self):
        return self.name


class Level(TimeStampedModel):
    name = models.CharField("niveau", max_length=100, unique=True)
    name_en = models.CharField("niveau en anglais", max_length=100, blank=True)
    name_ar = models.CharField("niveau en arabe", max_length=100, blank=True)
    order = models.PositiveSmallIntegerField("ordre", default=0)

    class Meta:
        ordering = ["order", "name"]
        verbose_name = "niveau scolaire"
        verbose_name_plural = "niveaux scolaires"

    def __str__(self):
        language = (get_language() or "fr").split("-")[0]
        return getattr(self, f"name_{language}", "") or self.name


class Series(TimeStampedModel):
    name = models.CharField("série", max_length=100, unique=True)
    level = models.ForeignKey(Level, on_delete=models.CASCADE, related_name="series")

    class Meta:
        ordering = ["name"]
        verbose_name = "série"
        verbose_name_plural = "séries"

    def __str__(self):
        return self.name


class Subject(TimeStampedModel):
    name = models.CharField("matière", max_length=100, unique=True)
    name_en = models.CharField("matière en anglais", max_length=100, blank=True)
    name_ar = models.CharField("matière en arabe", max_length=100, blank=True)
    slug = models.SlugField(unique=True)
    icon = models.CharField("icône", max_length=50, blank=True)

    class Meta:
        ordering = ["name"]
        verbose_name = "matière"
        verbose_name_plural = "matières"

    def __str__(self):
        language = (get_language() or "fr").split("-")[0]
        return getattr(self, f"name_{language}", "") or self.name
