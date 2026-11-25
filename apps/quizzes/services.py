from django.utils import timezone

from .models import Attempt


def grade_quiz(quiz, answers, student):
    questions = list(quiz.questions.prefetch_related("choices"))
    if not questions:
        raise ValueError("Ce quiz ne contient aucune question.")
    correct = sum(
        1
        for question in questions
        if question.choices.filter(pk=answers.get(str(question.pk)), is_correct=True).exists()
    )
    score = round(correct * 100 / len(questions))
    return Attempt.objects.create(student=student, quiz=quiz, score=score, completed_at=timezone.now())
