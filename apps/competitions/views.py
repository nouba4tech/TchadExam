from django.db.models import Count, Q
from django.http import FileResponse, Http404
from django.shortcuts import get_object_or_404, redirect, render
from django.templatetags.static import static
from django.utils.translation import gettext as _

from .forms import CompetitionFilterForm
from .models import Competition, CompetitionPaper, Organization


def competition_list(request):
    competitions = Competition.objects.filter(is_published=True).select_related(
        "organization", "country", "level"
    )
    filter_form = CompetitionFilterForm(request.GET or None)
    if filter_form.is_valid():
        if filter_form.cleaned_data["scope"]:
            competitions = competitions.filter(scope=filter_form.cleaned_data["scope"])
        if filter_form.cleaned_data["organization"]:
            competitions = competitions.filter(
                organization=filter_form.cleaned_data["organization"]
            )
    competitions = competitions.annotate(
        doc_count=Count("papers", filter=Q(papers__is_published=True))
    ).order_by("-doc_count", "title")
    scope_groups = [
        (label, [c for c in competitions if c.scope == value])
        for value, label in (
            (Competition.Scope.INTERNATIONAL, _("Concours internationaux")),
            (Competition.Scope.NATIONAL, _("Concours nationaux")),
        )
    ]
    organizations = Organization.objects.filter(competitions__is_published=True).distinct().order_by("name")
    return render(
        request,
        "competitions/competition_list.html",
        {
            "competitions": competitions,
            "scope_groups": [(label, items) for label, items in scope_groups if items],
            "filter_form": filter_form,
            "organizations": organizations,
        },
    )


def competition_detail(request, pk):
    competition = get_object_or_404(
        Competition.objects.prefetch_related("papers__subject"),
        pk=pk,
        is_published=True,
    )
    papers = [p for p in competition.papers.all() if p.is_published and p.has_document]
    papers.sort(key=lambda p: (p.order, p.id))
    return render(request, "competitions/competition_detail.html", {"competition": competition, "papers": papers})


def paper_download(request, pk):
    return _paper_file_response(pk, "file", as_attachment=True)


def paper_preview(request, pk):
    return _paper_file_response(pk, "file", as_attachment=False)


def correction_download(request, pk):
    return _paper_file_response(pk, "correction", as_attachment=True)


def correction_preview(request, pk):
    return _paper_file_response(pk, "correction", as_attachment=False)


def _paper_file_response(pk, field_name, *, as_attachment):
    paper = get_object_or_404(
        CompetitionPaper.objects.select_related("competition"),
        pk=pk,
        is_published=True,
        competition__is_published=True,
    )
    bundled = paper.bundled_file if field_name == "file" else paper.bundled_correction
    document = getattr(paper, field_name)
    if bundled and not document:
        return redirect(static(bundled))
    if not document:
        raise Http404("Aucun fichier publié pour ce document.")
    filename = document.name.rsplit("/", 1)[-1]
    response = FileResponse(
        document.open("rb"),
        as_attachment=as_attachment,
        filename=filename,
        content_type="application/pdf",
    )
    if not as_attachment:
        response["X-Frame-Options"] = "SAMEORIGIN"
    return response
