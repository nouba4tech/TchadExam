from django.contrib.auth.decorators import login_required
from django.shortcuts import render

from .models import Enrollment


@login_required
def my_courses(request):
    enrollments = Enrollment.objects.filter(student=request.user, is_active=True).select_related("course")
    return render(request, "learning/my_courses.html", {"enrollments": enrollments})
