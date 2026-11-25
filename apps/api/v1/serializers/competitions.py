from rest_framework import serializers

from apps.competitions.models import Competition


class CompetitionSerializer(serializers.ModelSerializer):
    class Meta:
        model = Competition
        fields = ("id", "title", "organization", "country", "level", "year", "description")
