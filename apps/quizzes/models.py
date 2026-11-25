from django.conf import settings
from django.db import models

from apps.core.models import TimeStampedModel
from apps.courses.models import Lesson


class Quiz(TimeStampedModel):
    lesson = models.OneToOneField(Lesson, on_delete=models.CASCADE, related_name="quiz")
    title = models.CharField("titre", max_length=180)
    passing_score = models.PositiveSmallIntegerField("score minimal (%)", default=60)
    is_published = models.BooleanField("publié", default=False)

    def __str__(self):
        return self.title


class Question(TimeStampedModel):
    quiz = models.ForeignKey(Quiz, on_delete=models.CASCADE, related_name="questions")
    text = models.TextField("question")
    order = models.PositiveSmallIntegerField("ordre", default=0)

    class Meta:
        ordering = ["order", "id"]

    def __str__(self):
        return self.text[:80]


class Choice(TimeStampedModel):
    question = models.ForeignKey(Question, on_delete=models.CASCADE, related_name="choices")
    text = models.CharField("réponse", max_length=300)
    is_correct = models.BooleanField("bonne réponse", default=False)

    def __str__(self):
        return self.text


class Attempt(TimeStampedModel):
    student = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="quiz_attempts")
    quiz = models.ForeignKey(Quiz, on_delete=models.CASCADE, related_name="attempts")
    score = models.PositiveSmallIntegerField("score (%)", default=0)
    completed_at = models.DateTimeField("terminé le", null=True, blank=True)

    class Meta:
        ordering = ["-created_at"]
