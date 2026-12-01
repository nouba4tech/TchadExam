from django.contrib import admin

from .models import Exam, ExamPaper, StudyResource


class ExamPaperInline(admin.TabularInline):
    model = ExamPaper
    extra = 0


@admin.register(Exam)
class ExamAdmin(admin.ModelAdmin):
    list_display = ("title", "country", "level", "year", "is_published")
    list_filter = ("country", "level", "year", "is_published")
    search_fields = ("title",)
    inlines = [ExamPaperInline]


@admin.register(ExamPaper)
class ExamPaperAdmin(admin.ModelAdmin):
    list_display = ("title", "exam", "subject", "download_count", "is_published")
    list_filter = ("subject", "is_published")
    search_fields = ("title", "exam__title", "subject__name")
    fields = ("exam", "subject", "title", "file", "bundled_file", "correction", "is_published")


@admin.register(StudyResource)
class StudyResourceAdmin(admin.ModelAdmin):
    list_display = ("title", "resource_type", "subject", "level", "cover_image", "is_published")
    list_filter = ("resource_type", "level", "subject", "is_published")
    search_fields = ("title", "source", "description", "subject__name", "level__name")
    filter_horizontal = ("series",)
