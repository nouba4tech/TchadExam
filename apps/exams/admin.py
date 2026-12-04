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
    list_display = (
        "title", "exam", "subject", "download_count", "has_correction", "correction_reviewed",
        "correction_is_premium", "is_published",
    )
    list_filter = (
        "subject", "is_published", "correction_is_premium", "correction_reviewed", "exam__level", "exam__year",
    )
    list_editable = ("correction_reviewed",)
    actions = ("publish", "unpublish", "make_correction_premium", "make_correction_free")
    search_fields = ("title", "exam__title", "subject__name")
    fields = (
        "exam", "subject", "title", "file", "bundled_file", "correction", "bundled_correction",
        "correction_text", "correction_reviewed", "correction_is_premium", "source_url", "is_published",
    )

    @admin.display(description="corrigé rédigé", boolean=True)
    def has_correction(self, obj):
        return obj.has_written_correction

    @admin.action(description="Publier les sujets sélectionnés")
    def publish(self, request, queryset):
        self.message_user(request, f"{queryset.update(is_published=True)} sujet(s) publié(s).")

    @admin.action(description="Dépublier les sujets sélectionnés")
    def unpublish(self, request, queryset):
        self.message_user(request, f"{queryset.update(is_published=False)} sujet(s) dépublié(s).")

    @admin.action(description="Réserver le corrigé aux abonnés")
    def make_correction_premium(self, request, queryset):
        self.message_user(request, f"{queryset.update(correction_is_premium=True)} corrigé(s) réservé(s).")

    @admin.action(description="Rendre le corrigé gratuit")
    def make_correction_free(self, request, queryset):
        self.message_user(request, f"{queryset.update(correction_is_premium=False)} corrigé(s) gratuit(s).")


@admin.register(StudyResource)
class StudyResourceAdmin(admin.ModelAdmin):
    list_display = ("title", "resource_type", "subject", "level", "cover_image", "is_premium", "is_published")
    list_filter = ("resource_type", "level", "subject", "is_published", "is_premium")
    list_editable = ("is_premium",)
    search_fields = ("title", "source", "description", "subject__name", "level__name")
    filter_horizontal = ("series",)
