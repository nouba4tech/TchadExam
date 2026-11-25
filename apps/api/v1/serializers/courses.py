from rest_framework import serializers

from apps.courses.models import Course


class CourseSerializer(serializers.ModelSerializer):
    instructor = serializers.StringRelatedField()
    category = serializers.StringRelatedField()

    class Meta:
        model = Course
        fields = ("id", "title", "slug", "category", "instructor", "summary", "price")
