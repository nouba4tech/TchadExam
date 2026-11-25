from rest_framework.viewsets import ReadOnlyModelViewSet

from apps.exams.models import Exam, ExamPaper
from apps.api.v1.serializers.exams import ExamPaperSerializer, ExamSerializer


class ExamViewSet(ReadOnlyModelViewSet):
    serializer_class = ExamSerializer

    def get_queryset(self):
        return Exam.objects.filter(is_published=True).select_related("country", "level", "series")


class ExamPaperViewSet(ReadOnlyModelViewSet):
    serializer_class = ExamPaperSerializer

    def get_queryset(self):
        return ExamPaper.objects.filter(is_published=True, exam__is_published=True).select_related(
            "exam", "subject"
        )
