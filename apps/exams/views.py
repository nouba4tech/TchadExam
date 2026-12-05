import hashlib
import re
from textwrap import wrap
from types import SimpleNamespace


class _Named(SimpleNamespace):
    """Objet léger affiché par son nom dans les gabarits (sujets externes)."""

    def __str__(self):
        return self.name

from django.core.paginator import Paginator
from django.db.models import Q
from django.http import FileResponse, Http404, HttpResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.template.loader import render_to_string
from django.templatetags.static import static

from apps.catalog.models import Level, Series, Subject
from apps.courses.models import Course
from .forms import ExamArchiveFilterForm, ExamFilterForm, StudyResourceFilterForm
from .models import Exam, ExamPaper, StudyResource
from .services import increment_download_count
from apps.payments.access import can_view_correction, has_premium_access, premium_required_response

PAPERS_PER_PAGE = 30
SUGGESTED_COURSE_SLUGS = ["art-oratoire", "ia-au-quotidien", "prompt-engineering"]


PUBLIC_BAC_D_TEXT_SOURCES = {
    2010: "https://sunudaara.com/bac/bac-maths-d-tchad-2010",
    2011: "https://sunudaara.com/bac/bac-maths-d-tchad-2011",
    2012: "https://sunudaara.com/bac/bac-maths-d-tchad-2012",
    2013: "https://sunudaara.com/bac/bac-maths-d-tchad-2013",
    2014: "https://sunudaara.com/bac/bac-maths-d-tchad-2014",
    2015: "https://sunudaara.com/bac/bac-maths-d-tchad-2015",
    2016: "https://sunudaara.com/bac/bac-maths-d-tchad-2016",
}

PUBLIC_BAC_D_PDF_SOURCES = {
    "physique-chimie": {
        "subject_name": "Physique-Chimie",
        "papers": {
            2019: {
                "url": "https://tchadeducation.com/wp-content/uploads/2022/03/Sujet-de-Physique-Chimie-Bac-D-2019.pdf",
                "source_page": "https://tchadeducation.com/download/physique-chimie-sujet-bac-tchad-serie-d-20019/",
            },
            2022: {
                "url": "https://tchadeducation.com/wp-content/uploads/2022/06/Sujet-de-Physique-Chimie-Bac-D-2022.pdf",
                "source_page": "https://tchadeducation.com/download/physique-chimie-sujet-bac-tchad-serie-d-2022/",
            },
        },
    },
    "biologie": {
        "subject_name": "Biologie / SVT",
        "papers": {
            2014: {
                "url": "https://tchadeducation.com/wp-content/uploads/2022/04/Sujet-de-Biologie-Bac-D-2014.pdf",
                "source_page": "https://tchadeducation.com/download/biologie-sujet-bac-tchad-serie-d-2014/",
            },
            2015: {
                "url": "https://tchadeducation.com/wp-content/uploads/2022/07/Sujet-de-SVT-Bac-D-2015-Tchad.pdf",
                "source_page": "https://tchadeducation.com/download/svt-sujet-bac-tchad-serie-d-2015/",
            },
            2016: {
                "url": "https://tchadeducation.com/wp-content/uploads/2022/07/Sujet-de-SVT-Bac-D-2016-Tchad.pdf",
                "source_page": "https://tchadeducation.com/download/svt-sujet-bac-tchad-serie-d-2016/",
            },
            2017: {
                "url": "https://tchadeducation.com/wp-content/uploads/2022/12/Sujet-de-SVT-Bac-D-2017-Tchad.pdf",
                "source_page": "https://tchadeducation.com/download/svt-sujet-bac-tchad-serie-d-2017/",
            },
            2018: {
                "url": "https://tchadeducation.com/wp-content/uploads/2022/12/Sujet-de-SVT-Bac-D-2018-Tchad.pdf",
                "source_page": "https://tchadeducation.com/download/svt-sujet-bac-tchad-serie-d-2018/",
            },
            2019: {
                "url": "https://tchadeducation.com/wp-content/uploads/2022/04/Sujet-de-Biologie-Bac-D-2019.pdf",
                "source_page": "https://tchadeducation.com/download/biologie-sujet-bac-tchad-serie-d-2019/",
            },
            2020: {
                "url": "https://tchadeducation.com/wp-content/uploads/2022/03/Sujet-de-Biologie-Bac-D-2020.pdf",
                "source_page": "https://tchadeducation.com/download/biologie-sujet-bac-tchad-serie-d-2020/",
            },
            2021: {
                "url": "https://tchadeducation.com/wp-content/uploads/2022/03/Sujet-de-Biologie-Bac-D-2021.pdf",
                "source_page": "https://tchadeducation.com/download/biologie-sujet-bac-tchad-serie-d-2021/",
            },
            2022: {
                "url": "https://tchadeducation.com/wp-content/uploads/2022/06/Sujet-de-SVT-Bac-D-2022-Tchad.pdf",
                "source_page": "https://tchadeducation.com/download/svt-sujet-bac-tchad-serie-d-2022/",
            },
            2023: {
                "url": "https://tchadeducation.com/wp-content/uploads/2024/01/Sujet-de-SVT-Bac-D-2023-Tchad.pdf",
                "source_page": "https://tchadeducation.com/download/svt-sujet-bac-tchad-serie-d-2023/",
            },
        },
    },
}


def exam_list(request):
    exams = Exam.objects.filter(is_published=True).select_related(
        "country", "level", "series"
    ).order_by("level__order", "-year", "title")
    filter_form = ExamArchiveFilterForm(request.GET or None)
    if filter_form.is_valid():
        if filter_form.cleaned_data["year"]:
            exams = exams.filter(year=filter_form.cleaned_data["year"])
        if filter_form.cleaned_data["level"]:
            exams = exams.filter(level=filter_form.cleaned_data["level"])
    return render(request, "exams/exam_list.html", {"exams": exams, "levels": Level.objects.all(), "filter_form": filter_form})


def paper_list(request):
    papers = ExamPaper.objects.filter(is_published=True, exam__is_published=True).select_related(
        "exam", "subject", "exam__level", "exam__series", "exam__country"
    ).order_by("exam__level__order", "exam__series__name", "-exam__year", "subject__name").defer(
        "correction_text"
    ).annotate(has_corr=~Q(correction_text=""))
    filter_form = ExamFilterForm(request.GET or None)
    filters = {}
    if filter_form.is_valid():
        filters = filter_form.cleaned_data
        if filters["q"]:
            papers = papers.filter(title__icontains=filters["q"])
        if filters["year"]:
            papers = papers.filter(exam__year=filters["year"])
        if filters["level"]:
            papers = papers.filter(exam__level=filters["level"])
        if filters["series"]:
            papers = papers.filter(exam__series=filters["series"])
        if filters["subject"]:
            papers = papers.filter(subject__slug=filters["subject"].slug)
        if filters["exam"]:
            papers = papers.filter(exam=filters["exam"])

    external_papers = []
    # Les sujets déjà importés dans la banque remplacent les liens externes.
    imported_bac_d = set(
        ExamPaper.objects.filter(
            is_published=True, exam__is_published=True, exam__series__name="D"
        ).values_list("subject__slug", "exam__year")
    )
    terminale = Level.objects.filter(name="Terminale").first() or _Named(name="Terminale", order=2)
    if not filters.get("exam"):
        level_matches = not filters.get("level") or filters["level"].name == "Terminale"
        series_matches = not filters.get("series") or filters["series"].name == "D"
        subject_slug = filters["subject"].slug if filters.get("subject") else None
        if level_matches and series_matches and subject_slug in (None, "mathematiques"):
            for year, source_url in PUBLIC_BAC_D_TEXT_SOURCES.items():
                if ("mathematiques", year) in imported_bac_d:
                    continue
                title = f"Sujet de mathématiques — Bac D Tchad {year}"
                if filters.get("year") and filters["year"] != year:
                    continue
                if filters.get("q") and filters["q"].casefold() not in title.casefold():
                    continue
                external_papers.append(
                    SimpleNamespace(
                        title=title,
                        exam=SimpleNamespace(
                            title=f"Baccalauréat Tchad — Série D ({year})",
                            year=year,
                            country=_Named(name="Tchad"),
                            level=terminale,
                            series=_Named(name="D"),
                        ),
                        subject=_Named(name="Mathématiques"),
                        file=None,
                        bundled_file="",
                        source_url=source_url,
                        is_external=True,
                        is_external_pdf=False,
                    )
                )
        if level_matches and series_matches:
            for subject_code, catalog in PUBLIC_BAC_D_PDF_SOURCES.items():
                if subject_slug not in (None, subject_code):
                    continue
                for year, source in catalog["papers"].items():
                    db_slug = "biologie-svt" if subject_code == "biologie" else subject_code
                    if (db_slug, year) in imported_bac_d:
                        continue
                    title = f"Sujet de {catalog['subject_name']} — Bac D Tchad {year}"
                    if filters.get("year") and filters["year"] != year:
                        continue
                    if filters.get("q") and filters["q"].casefold() not in title.casefold():
                        continue
                    external_papers.append(
                        SimpleNamespace(
                            title=title,
                            exam=SimpleNamespace(
                                title=f"Baccalauréat Tchad — Série D ({year})",
                                year=year,
                                country=_Named(name="Tchad"),
                                level=terminale,
                                series=_Named(name="D"),
                            ),
                            subject=_Named(name=catalog["subject_name"]),
                            file=None,
                            bundled_file="",
                            source_url=source["url"],
                            source_page_url=source["source_page"],
                            is_external=True,
                            is_external_pdf=True,
                        )
                    )

    papers = list(papers) + external_papers
    papers.sort(
        key=lambda paper: (
            paper.exam.level.order,
            paper.exam.series.name if paper.exam.series else "",
            -paper.exam.year,
            paper.subject.name,
        )
    )
    page_obj = Paginator(papers, PAPERS_PER_PAGE).get_page(request.GET.get("page"))
    return render(
        request,
        "exams/paper_list.html",
        {"papers": page_obj.object_list, "page_obj": page_obj, "total_count": len(papers), "filter_form": filter_form},
    )


def correction(request, pk):
    from django.conf import settings
    from django.utils.safestring import mark_safe

    from apps.payments.forms import ManualPaymentForm
    from apps.payments.models import CorrectionPurchase, MobileMoneyAccount
    from apps.payments.providers import get_provider
    from .rendering import render_correction

    paper = get_object_or_404(
        ExamPaper.objects.select_related("exam", "subject", "exam__series", "exam__level"),
        pk=pk,
        is_published=True,
        exam__is_published=True,
    )
    if not paper.has_written_correction:
        raise Http404("Aucun corrigé rédigé pour ce sujet.")
    if can_view_correction(request.user, paper):
        return render(
            request,
            "exams/correction.html",
            {"paper": paper, "correction_html": mark_safe(render_correction(paper.correction_text))},
        )
    pending = None
    if request.user.is_authenticated:
        pending = CorrectionPurchase.objects.filter(
            user=request.user, paper__in=paper.sibling_papers(), status=CorrectionPurchase.Status.PENDING
        ).first()
    preview_lines = [line for line in paper.correction_text.splitlines() if line.strip()][:2]
    online_enabled = get_provider().is_configured
    response = render(
        request,
        "exams/correction_locked.html",
        {
            "paper": paper,
            "price": settings.CORRECTION_PRICE,
            # Paiement automatique actif : pas de transfert manuel (aucun contact élève/propriétaire).
            "accounts": MobileMoneyAccount.objects.none() if online_enabled else MobileMoneyAccount.objects.filter(is_active=True),
            "form": ManualPaymentForm(),
            "pending": pending,
            "online_enabled": online_enabled,
            "preview_html": mark_safe(render_correction("\n\n".join(preview_lines))),
        },
    )
    response["Cache-Control"] = "private, no-store"
    return response


def paper_detail(request, pk):
    paper = get_object_or_404(
        ExamPaper.objects.select_related("exam", "subject"),
        pk=pk,
        is_published=True,
        exam__is_published=True,
    )
    # Formations utiles aux candidats, mises en avant sous chaque sujet.
    suggested_courses = Course.objects.filter(
        status=Course.Status.PUBLISHED, slug__in=SUGGESTED_COURSE_SLUGS
    ).exclude(external_url="")
    return render(
        request,
        "exams/paper_detail.html",
        {"paper": paper, "suggested_courses": suggested_courses},
    )


def paper_download(request, pk):
    paper = get_object_or_404(
        ExamPaper.objects.select_related("exam"),
        pk=pk,
        is_published=True,
        exam__is_published=True,
    )
    if paper.bundled_file and not paper.file:
        increment_download_count(paper.pk)
        return redirect(static(paper.bundled_file))
    if not paper.file:
        raise Http404("Aucun fichier n'est publié pour ce sujet.")
    filename = paper.file.name.rsplit("/", 1)[-1]
    response = FileResponse(paper.file.open("rb"), as_attachment=True, filename=filename)
    increment_download_count(paper.pk)
    return response


def paper_preview(request, pk):
    paper = get_object_or_404(
        ExamPaper.objects.select_related("exam"),
        pk=pk,
        is_published=True,
        exam__is_published=True,
    )
    if paper.bundled_file and not paper.file:
        response = redirect(static(paper.bundled_file))
        response["X-Frame-Options"] = "SAMEORIGIN"
        return response
    if not paper.file:
        raise Http404("Aucun fichier n'est publié pour ce sujet.")
    filename = paper.file.name.rsplit("/", 1)[-1]
    response = FileResponse(
        paper.file.open("rb"),
        as_attachment=False,
        filename=filename,
        content_type="application/pdf",
    )
    response["X-Frame-Options"] = "SAMEORIGIN"
    return response


def paper_correction_download(request, pk):
    paper = get_object_or_404(
        ExamPaper.objects.select_related("exam"),
        pk=pk,
        is_published=True,
        exam__is_published=True,
    )
    if not can_view_correction(request.user, paper):
        return redirect("exams:correction", pk=paper.pk)
    if paper.bundled_correction and not paper.correction:
        return redirect(static(paper.bundled_correction))
    if not paper.correction:
        raise Http404("Aucun corrigé n'est publié pour ce sujet.")
    filename = paper.correction.name.rsplit("/", 1)[-1]
    return FileResponse(paper.correction.open("rb"), as_attachment=True, filename=filename)


def resource_list(request):
    resources = StudyResource.objects.filter(is_published=True).select_related("subject", "level").prefetch_related(
        "series"
    )
    filter_form = StudyResourceFilterForm(request.GET or None)
    if filter_form.is_valid():
        filters = filter_form.cleaned_data
        if filters["q"]:
            keywords = re.findall(r"\w+", filters["q"], flags=re.UNICODE)
            if not keywords:
                resources = resources.none()
            else:
                for keyword in keywords:
                    resources = resources.filter(title__icontains=keyword)
        if filters["level"]:
            resources = resources.filter(level=filters["level"])
        if filters["series"]:
            resources = resources.filter(series=filters["series"])
    series_options = [
        {
            "series": series,
            "count": StudyResource.objects.filter(is_published=True, series=series).count(),
        }
        for series in Series.objects.filter(level__name="Terminale").order_by("name")
    ]
    context = {
        "resources": resources,
        "filter_form": filter_form,
        "series_options": series_options,
    }
    return render(request, "exams/resource_list.html", context)


def resource_detail(request, pk):
    resource = get_object_or_404(
        StudyResource.objects.select_related("subject", "level").prefetch_related("series"),
        pk=pk,
        is_published=True,
    )
    return render(request, "exams/resource_detail.html", {"resource": resource})


def resource_cover(request, pk):
    resource = get_object_or_404(
        StudyResource.objects.select_related("subject", "level"),
        pk=pk,
        is_published=True,
    )
    if resource.cover_image:
        content_types = {
            ".jpg": "image/jpeg",
            ".jpeg": "image/jpeg",
            ".png": "image/png",
            ".webp": "image/webp",
        }
        extension = resource.cover_image.name.rsplit(".", 1)[-1].lower()
        content_type = content_types.get(f".{extension}")
        if not content_type:
            raise Http404("Format de couverture non pris en charge.")
        response = FileResponse(
            resource.cover_image.open("rb"),
            content_type=content_type,
        )
        response["Cache-Control"] = "public, max-age=3600"
        return response

    subject_slug = resource.subject.slug
    title = resource.title.casefold()
    cover_hash = hashlib.sha256(f"{resource.pk}:{resource.title}".encode()).digest()
    palettes = (
        ("#172554", "#5b21b6", "#f3c743"),
        ("#063b4a", "#0f766e", "#ffc857"),
        ("#102c68", "#1762c4", "#ffcb69"),
        ("#54204f", "#a83268", "#f5d76e"),
        ("#32420f", "#788b2c", "#ffbd69"),
        ("#48260b", "#a65320", "#f4d35e"),
        ("#243047", "#526d82", "#f28482"),
        ("#3a1c71", "#d76d77", "#ffaf7a"),
    )
    if "stat" in title:
        variants = ("statistics",)
    elif "math" in subject_slug:
        variants = ("statistics", "geometry", "formula")
    elif "physique" in subject_slug and "seconde" in title:
        variants = ("chemistry", "flask", "molecule")
    elif "physique" in subject_slug:
        variants = ("physics", "wave", "mechanics")
    elif "biologie" in subject_slug or "svt" in subject_slug:
        variants = ("biology", "cells", "dna")
    else:
        variants = ("general", "notebook", "globe")
    variant = variants[cover_hash[0] % len(variants)]
    palette = palettes[cover_hash[1] % len(palettes)]
    title_lines = wrap(
        resource.title,
        width=29,
        max_lines=3,
        placeholder="…",
        break_long_words=True,
        break_on_hyphens=False,
    )
    svg = render_to_string(
        "exams/resource_cover.svg",
        {
            "resource": resource,
            "variant": variant,
            "palette": palette,
            "art_x": 700 + cover_hash[2] % 140,
            "art_y": 175 + cover_hash[3] % 120,
            "art_rotation": cover_hash[4] % 360,
            "title_lines": title_lines,
        },
    )
    response = HttpResponse(svg, content_type="image/svg+xml; charset=utf-8")
    response["Cache-Control"] = "public, max-age=3600"
    return response


def resource_download(request, pk):
    resource = get_object_or_404(
        StudyResource,
        pk=pk,
        is_published=True,
    )
    if resource.is_premium and not has_premium_access(request.user):
        return premium_required_response(request)
    if resource.bundled_file and not resource.file:
        return redirect(static(resource.bundled_file))
    if not resource.file:
        raise Http404("Aucun fichier n'est publié pour cette ressource.")
    filename = resource.file.name.rsplit("/", 1)[-1]
    return FileResponse(resource.file.open("rb"), as_attachment=True, filename=filename)


def resource_preview(request, pk):
    resource = get_object_or_404(StudyResource, pk=pk, is_published=True)
    if resource.is_premium and not has_premium_access(request.user):
        return premium_required_response(request)
    if resource.bundled_file and not resource.file:
        return redirect(static(resource.bundled_file))
    if not resource.file:
        raise Http404("Aucun fichier n'est publié pour cette ressource.")
    filename = resource.file.name.rsplit("/", 1)[-1]
    response = FileResponse(
        resource.file.open("rb"),
        as_attachment=False,
        filename=filename,
        content_type="application/pdf",
    )
    response["X-Frame-Options"] = "SAMEORIGIN"
    return response
