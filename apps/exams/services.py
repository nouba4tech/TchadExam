from django.db.models import F

from .models import ExamPaper


def increment_download_count(paper_id):
    return ExamPaper.objects.filter(pk=paper_id).update(download_count=F("download_count") + 1)
