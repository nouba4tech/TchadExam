from django.conf import settings
from django.db import models

from apps.core.models import TimeStampedModel
from apps.courses.models import Course, Lesson


class Enrollment(TimeStampedModel):
    student = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="enrollments")
    course = models.ForeignKey(Course, on_delete=models.CASCADE, related_name="enrollments")
    is_active = models.BooleanField("actif", default=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(fields=["student", "course"], name="unique_course_enrollment")
        ]
        ordering = ["-created_at"]

    def __str__(self):
        return f"{self.student} — {self.course}"

    @property
    def progress_percent(self):
        total = self.course.modules.aggregate(count=models.Count("lessons"))["count"]
        if not total:
            return 0
        completed = self.progress.filter(is_completed=True).count()
        return round(completed * 100 / total)


class LessonProgress(TimeStampedModel):
    enrollment = models.ForeignKey(Enrollment, on_delete=models.CASCADE, related_name="progress")
    lesson = models.ForeignKey(Lesson, on_delete=models.CASCADE, related_name="progress_records")
    is_completed = models.BooleanField("terminée", default=False)
    completed_at = models.DateTimeField("terminée le", null=True, blank=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(fields=["enrollment", "lesson"], name="unique_lesson_progress")
        ]


class Certificate(TimeStampedModel):
    enrollment = models.OneToOneField(Enrollment, on_delete=models.CASCADE, related_name="certificate")
    certificate_number = models.CharField("numéro", max_length=40, unique=True)
    issued_at = models.DateTimeField("délivré le", auto_now_add=True)
    file = models.FileField("certificat PDF", upload_to="certificates/", blank=True)
