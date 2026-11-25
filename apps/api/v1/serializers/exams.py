from rest_framework import serializers

from apps.exams.models import Exam, ExamPaper


class ExamSerializer(serializers.ModelSerializer):
    class Meta:
        model = Exam
        fields = ("id", "title", "country", "level", "series", "year", "description")


class ExamPaperSerializer(serializers.ModelSerializer):
    class Meta:
        model = ExamPaper
        fields = ("id", "exam", "subject", "title", "download_count")
