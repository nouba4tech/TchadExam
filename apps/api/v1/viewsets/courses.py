from rest_framework.viewsets import ReadOnlyModelViewSet

from apps.courses.models import Course
from apps.api.v1.serializers.courses import CourseSerializer


class CourseViewSet(ReadOnlyModelViewSet):
    queryset = Course.objects.filter(status=Course.Status.PUBLISHED).select_related(
        "category", "instructor"
    )
    serializer_class = CourseSerializer
