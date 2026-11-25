from django.db.models import Count
from django.shortcuts import render

from apps.competitions.models import Competition
from apps.courses.models import Course
from apps.exams.models import Exam, ExamPaper


def home(request):
    context = {
        "exam_count": Exam.objects.filter(is_published=True).count(),
        "paper_count": ExamPaper.objects.filter(is_published=True, exam__is_published=True).count(),
        "course_count": Course.objects.filter(status=Course.Status.PUBLISHED).count(),
        "recent_exams": Exam.objects.filter(is_published=True).select_related("country", "level")[:3],
        "featured_courses": Course.objects.filter(status=Course.Status.PUBLISHED)
        .select_related("category", "instructor")
        .annotate(lesson_count=Count("modules__lessons"))[:3],
        "competitions": Competition.objects.filter(is_published=True).select_related("organization")[:3],
    }
    return render(request, "home.html", context)
