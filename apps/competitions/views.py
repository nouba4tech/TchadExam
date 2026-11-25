from django.shortcuts import get_object_or_404, render

from .models import Competition


def competition_list(request):
    competitions = Competition.objects.filter(is_published=True).select_related(
        "organization", "country", "level"
    )
    return render(request, "competitions/competition_list.html", {"competitions": competitions})


def competition_detail(request, pk):
    competition = get_object_or_404(
        Competition.objects.prefetch_related("papers__subject"),
        pk=pk,
        is_published=True,
    )
    return render(request, "competitions/competition_detail.html", {"competition": competition})
