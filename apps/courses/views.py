from django.contrib.auth.views import redirect_to_login
from django.core.exceptions import PermissionDenied
from django.http import FileResponse, Http404
from django.shortcuts import get_object_or_404, render

from apps.learning.models import Enrollment
from .models import Course, Lesson


def course_list(request):
    courses = Course.objects.filter(status=Course.Status.PUBLISHED).select_related("category", "instructor")
    if request.GET.get("q"):
        courses = courses.filter(title__icontains=request.GET["q"])
    return render(request, "courses/course_list.html", {"courses": courses})


def course_detail(request, slug):
    course = get_object_or_404(
        Course.objects.prefetch_related("modules__lessons"),
        slug=slug,
        status=Course.Status.PUBLISHED,
    )
    has_course_access = request.user.is_authenticated and Enrollment.objects.filter(
        student=request.user, course=course, is_active=True
    ).exists()
    return render(
        request,
        "courses/course_detail.html",
        {"course": course, "has_course_access": has_course_access},
    )


def lesson_resource_download(request, pk):
    lesson = get_object_or_404(
        Lesson.objects.select_related("module__course"),
        pk=pk,
        module__course__status=Course.Status.PUBLISHED,
    )
    if not lesson.resource:
        raise Http404("Aucun document n'est associé à cette leçon.")
    if not lesson.is_preview:
        if not request.user.is_authenticated:
            return redirect_to_login(request.get_full_path())
        has_access = Enrollment.objects.filter(
            student=request.user, course=lesson.module.course, is_active=True
        ).exists()
        if not has_access:
            raise PermissionDenied("Une inscription active à la formation est requise.")
    filename = lesson.resource.name.rsplit("/", 1)[-1]
    return FileResponse(lesson.resource.open("rb"), as_attachment=True, filename=filename)
