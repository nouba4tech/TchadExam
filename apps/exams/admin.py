from django.contrib import admin

from .models import Exam, ExamPaper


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
