from django.shortcuts import render

from .models import Plan


def plans(request):
    return render(request, "payments/plans.html", {"plans": Plan.objects.filter(is_active=True)})
