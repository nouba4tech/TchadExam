from django import forms

from apps.catalog.models import Level, Subject


class ExamFilterForm(forms.Form):
    q = forms.CharField(label="Recherche", required=False)
    level = forms.ModelChoiceField(label="Niveau", queryset=Level.objects.all(), required=False)
    subject = forms.ModelChoiceField(label="Matière", queryset=Subject.objects.all(), required=False)
