from django import forms
from django.utils.translation import gettext_lazy as _

from .models import Competition, Organization


class CompetitionFilterForm(forms.Form):
    scope = forms.ChoiceField(
        label=_("Catégorie"),
        choices=[("", _("Toutes les catégories")), *Competition.Scope.choices],
        required=False,
    )
    organization = forms.ModelChoiceField(
        label=_("Organisme"),
        queryset=Organization.objects.none(),
        required=False,
    )

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["organization"].queryset = Organization.objects.order_by("name")
