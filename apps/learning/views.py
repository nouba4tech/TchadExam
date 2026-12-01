from django.contrib.auth.decorators import login_required
from django.http import FileResponse, Http404
from django.shortcuts import get_object_or_404, render

from .models import Certificate, Enrollment


@login_required
def my_courses(request):
    enrollments = Enrollment.objects.filter(student=request.user, is_active=True).select_related("course")
    return render(request, "learning/my_courses.html", {"enrollments": enrollments})


@login_required
def certificate_detail(request, pk):
    certificate = get_object_or_404(Certificate, pk=pk, enrollment__student=request.user)
    return render(request, "learning/certificate.html", {"certificate": certificate})


@login_required
def certificate_download(request, pk):
    certificate = get_object_or_404(Certificate, pk=pk, enrollment__student=request.user)
    if not certificate.file:
        raise Http404("Aucun fichier n'est associé à ce certificat.")
    filename = certificate.file.name.rsplit("/", 1)[-1]
    return FileResponse(certificate.file.open("rb"), as_attachment=True, filename=filename)
