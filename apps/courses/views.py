from django.shortcuts import get_object_or_404, render

from .models import Course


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
    return render(request, "courses/course_detail.html", {"course": course})
