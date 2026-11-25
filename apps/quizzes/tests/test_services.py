import pytest

from apps.accounts.models import User
from apps.courses.models import Course, CourseCategory, Lesson, Module
from apps.quizzes.models import Choice, Question, Quiz
from apps.quizzes.services import grade_quiz


@pytest.mark.django_db
def test_grade_quiz_records_percentage_score():
    student = User.objects.create_user(
        username="learner", email="learner@example.com", password="test-password"
    )
    instructor = User.objects.create_user(
        username="teacher", email="teacher@example.com", password="test-password"
    )
    category = CourseCategory.objects.create(name="Langues", slug="langues")
    course = Course.objects.create(
        title="Français",
        slug="francais",
        category=category,
        instructor=instructor,
        summary="Résumé",
        description="Description",
    )
    module = Module.objects.create(course=course, title="Module 1")
    lesson = Lesson.objects.create(module=module, title="Leçon 1")
    quiz = Quiz.objects.create(lesson=lesson, title="Quiz 1")
    question = Question.objects.create(quiz=quiz, text="Quelle langue parle-t-on ici ?")
    correct = Choice.objects.create(question=question, text="Français", is_correct=True)
    Choice.objects.create(question=question, text="Anglais", is_correct=False)

    attempt = grade_quiz(quiz, {str(question.pk): correct.pk}, student)

    assert attempt.score == 100
    assert attempt.completed_at is not None
