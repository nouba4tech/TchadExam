from django.http import FileResponse
from django.shortcuts import get_object_or_404, render

from apps.catalog.models import Level
from .models import Exam, ExamPaper
from .services import increment_download_count


def exam_list(request):
    exams = Exam.objects.filter(is_published=True).select_related("country", "level", "series")
    if request.GET.get("year"):
        exams = exams.filter(year=request.GET["year"])
    if request.GET.get("level"):
        exams = exams.filter(level_id=request.GET["level"])
    return render(request, "exams/exam_list.html", {"exams": exams, "levels": Level.objects.all()})


def paper_list(request):
    papers = ExamPaper.objects.filter(is_published=True, exam__is_published=True).select_related(
        "exam", "subject"
    )
    if request.GET.get("q"):
        papers = papers.filter(title__icontains=request.GET["q"])
    if request.GET.get("exam"):
        papers = papers.filter(exam_id=request.GET["exam"])
    if request.GET.get("subject"):
        papers = papers.filter(subject_id=request.GET["subject"])
    return render(request, "exams/paper_list.html", {"papers": papers})


def paper_detail(request, pk):
    paper = get_object_or_404(
        ExamPaper.objects.select_related("exam", "subject"),
        pk=pk,
        is_published=True,
        exam__is_published=True,
    )
    return render(request, "exams/paper_detail.html", {"paper": paper})


def paper_download(request, pk):
    paper = get_object_or_404(
        ExamPaper.objects.select_related("exam"),
        pk=pk,
        is_published=True,
        exam__is_published=True,
    )
    filename = paper.file.name.rsplit("/", 1)[-1]
    response = FileResponse(paper.file.open("rb"), as_attachment=True, filename=filename)
    increment_download_count(paper.pk)
    return response
