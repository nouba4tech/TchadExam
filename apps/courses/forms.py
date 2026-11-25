from django import forms


class CourseSearchForm(forms.Form):
    q = forms.CharField(label="Rechercher une formation", required=False)
