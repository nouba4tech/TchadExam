from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404, render

from .models import Quiz


@login_required
def quiz_detail(request, pk):
    quiz = get_object_or_404(Quiz.objects.prefetch_related("questions__choices"), pk=pk, is_published=True)
    return render(request, "quizzes/quiz_detail.html", {"quiz": quiz})
