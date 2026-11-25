from rest_framework.viewsets import ReadOnlyModelViewSet

from apps.competitions.models import Competition
from apps.api.v1.serializers.competitions import CompetitionSerializer


class CompetitionViewSet(ReadOnlyModelViewSet):
    queryset = Competition.objects.filter(is_published=True).select_related(
        "organization", "country", "level"
    )
    serializer_class = CompetitionSerializer
