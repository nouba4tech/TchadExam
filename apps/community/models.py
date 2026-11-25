from django.conf import settings
from django.db import models

from apps.core.models import TimeStampedModel
from apps.exams.models import ExamPaper


class Favorite(TimeStampedModel):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="favorites")
    paper = models.ForeignKey(ExamPaper, on_delete=models.CASCADE, related_name="favorites")

    class Meta:
        constraints = [
            models.UniqueConstraint(fields=["user", "paper"], name="unique_user_favorite_paper")
        ]


class Comment(TimeStampedModel):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="comments")
    paper = models.ForeignKey(ExamPaper, on_delete=models.CASCADE, related_name="comments")
    body = models.TextField("commentaire", max_length=2000)
    is_approved = models.BooleanField("approuvé", default=False)

    class Meta:
        ordering = ["-created_at"]


class Report(TimeStampedModel):
    class Status(models.TextChoices):
        OPEN = "open", "Ouvert"
        REVIEWED = "reviewed", "Examiné"
        CLOSED = "closed", "Fermé"

    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True)
    paper = models.ForeignKey(ExamPaper, on_delete=models.CASCADE, related_name="reports")
    reason = models.TextField("motif")
    status = models.CharField("statut", max_length=10, choices=Status.choices, default=Status.OPEN)
