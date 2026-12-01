from types import SimpleNamespace

from django import forms
from django.utils.translation import gettext_lazy as _

from apps.catalog.models import Level, Series, Subject
from .models import Exam


class ExamSubjectFilterField(forms.ModelChoiceField):
    external_biology_value = "external:biologie"

    def to_python(self, value):
        if value == self.external_biology_value:
            return SimpleNamespace(name=_("Biologie / SVT"), slug="biologie")
        return super().to_python(value)


class ExamFilterForm(forms.Form):
    q = forms.CharField(label=_("Recherche"), required=False)
    year = forms.IntegerField(label=_("Année"), min_value=1900, max_value=2100, required=False)
    level = forms.ModelChoiceField(label=_("Niveau"), queryset=Level.objects.all(), required=False)
    series = forms.ModelChoiceField(label=_("Série"), queryset=Series.objects.all(), required=False)
    subject = ExamSubjectFilterField(
        label=_("Matière"), queryset=Subject.objects.all(), required=False
    )
    exam = forms.ModelChoiceField(
        label=_("Examen"), queryset=Exam.objects.filter(is_published=True), required=False
    )

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        subject_field = self.fields["subject"]
        if not subject_field.queryset.filter(slug="biologie").exists():
            subject_field.choices = [
                *subject_field.choices,
                (subject_field.external_biology_value, _("Biologie / SVT")),
            ]


class ExamArchiveFilterForm(forms.Form):
    year = forms.IntegerField(label=_("Année"), min_value=1900, max_value=2100, required=False)
    level = forms.ModelChoiceField(label=_("Niveau"), queryset=Level.objects.all(), required=False)


class StudyResourceFilterForm(forms.Form):
    q = forms.CharField(label=_("Nom du document"), required=False)
    level = forms.ModelChoiceField(label=_("Niveau"), queryset=Level.objects.all(), required=False)
    series = forms.ModelChoiceField(label=_("Série du Bac"), queryset=Series.objects.all(), required=False)
