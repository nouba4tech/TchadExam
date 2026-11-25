from django.db import models
from django.urls import reverse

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
    file = models.FileField("sujet PDF", upload_to="subjects/%Y/", validators=[validate_upload(30)])
    correction = models.FileField(
        "corrigé PDF", upload_to="corrections/%Y/", blank=True, validators=[validate_upload(30)]
    )
    download_count = models.PositiveIntegerField("téléchargements", default=0)
    is_published = models.BooleanField("publié", default=False)

    class Meta:
        ordering = ["subject__name", "title"]

    def __str__(self):
        return self.title

    def get_absolute_url(self):
        return reverse("exams:paper_detail", kwargs={"pk": self.pk})
