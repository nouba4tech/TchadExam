from django.contrib import admin

from .models import Certificate, Enrollment, LessonProgress


class LessonProgressInline(admin.TabularInline):
    model = LessonProgress
    extra = 0


@admin.register(Enrollment)
class EnrollmentAdmin(admin.ModelAdmin):
    list_display = ("student", "course", "is_active", "created_at")
    list_filter = ("is_active",)
    inlines = [LessonProgressInline]


admin.site.register(Certificate)
