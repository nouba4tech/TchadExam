from django.contrib.auth.decorators import login_required
from django.shortcuts import render

from .models import Favorite


@login_required
def favorites(request):
    items = Favorite.objects.filter(user=request.user).select_related("paper__exam", "paper__subject")
    return render(request, "community/favorites.html", {"favorites": items})
