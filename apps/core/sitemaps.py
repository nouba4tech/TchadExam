from django.contrib.sitemaps import Sitemap
from django.urls import reverse

from apps.competitions.models import Competition
from apps.courses.models import Course
from apps.exams.models import ExamPaper, StudyResource


class StaticSitemap(Sitemap):
    changefreq = "weekly"
    priority = 0.8
    protocol = "https"

    def items(self):
        return [
            "home", "exams:list", "exams:papers", "exams:resources", "competitions:list",
            "courses:list", "payments:plans", "core:legal", "core:terms", "core:privacy",
        ]

    def location(self, item):
        return reverse(item)


class ExamPaperSitemap(Sitemap):
    changefreq = "monthly"
    priority = 0.7
    protocol = "https"

    def items(self):
        return ExamPaper.objects.filter(is_published=True, exam__is_published=True).order_by("pk")

    def lastmod(self, obj):
        return obj.updated_at


class StudyResourceSitemap(Sitemap):
    changefreq = "monthly"
    priority = 0.6
    protocol = "https"

    def items(self):
        return StudyResource.objects.filter(is_published=True).order_by("pk")

    def lastmod(self, obj):
        return obj.updated_at


class CompetitionSitemap(Sitemap):
    changefreq = "monthly"
    priority = 0.6
    protocol = "https"

    def items(self):
        return Competition.objects.filter(is_published=True).order_by("pk")

    def location(self, obj):
        return reverse("competitions:detail", args=[obj.pk])

    def lastmod(self, obj):
        return obj.updated_at


class CourseSitemap(Sitemap):
    changefreq = "weekly"
    priority = 0.7
    protocol = "https"

    def items(self):
        return Course.objects.filter(status=Course.Status.PUBLISHED).order_by("pk")

    def lastmod(self, obj):
        return obj.updated_at


SITEMAPS = {
    "pages": StaticSitemap,
    "sujets": ExamPaperSitemap,
    "ressources": StudyResourceSitemap,
    "concours": CompetitionSitemap,
    "formations": CourseSitemap,
}
