from django.contrib import admin

from .models import Competition, CompetitionPaper, Organization


class CompetitionPaperInline(admin.TabularInline):
    model = CompetitionPaper
    extra = 0


@admin.register(Competition)
class CompetitionAdmin(admin.ModelAdmin):
    list_display = ("title", "organization", "scope", "year", "is_published")
    list_filter = ("scope", "organization", "country", "year", "is_published")
    inlines = [CompetitionPaperInline]


@admin.register(Organization)
class OrganizationAdmin(admin.ModelAdmin):
    list_display = ("name", "website")
