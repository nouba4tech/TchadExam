from django.db.models import Count

from .models import Enrollment


def course_progress(enrollment):
    total = enrollment.course.modules.aggregate(total=Count("lessons"))["total"]
    if not total:
        return 0
    completed = enrollment.progress.filter(is_completed=True).count()
    return round(completed * 100 / total)


def issue_certificate(enrollment):
    if course_progress(enrollment) < 100:
        raise ValueError("Le certificat est délivré uniquement après la fin de la formation.")
    from uuid import uuid4

    certificate, _ = enrollment.certificate.get_or_create(
        defaults={"certificate_number": uuid4().hex[:16].upper()}
    )
    return certificate
