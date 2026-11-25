from rest_framework.routers import DefaultRouter

from apps.api.v1.viewsets.competitions import CompetitionViewSet
from apps.api.v1.viewsets.courses import CourseViewSet
from apps.api.v1.viewsets.exams import ExamPaperViewSet, ExamViewSet

router = DefaultRouter()
router.register("exams", ExamViewSet, basename="exam")
router.register("sujets", ExamPaperViewSet, basename="exam-paper")
router.register("concours", CompetitionViewSet, basename="competition")
router.register("formations", CourseViewSet, basename="course")

urlpatterns = router.urls
