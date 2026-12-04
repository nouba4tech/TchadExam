import re

from django import forms
from django.utils.translation import gettext_lazy as _

from .models import CorrectionPurchase, MobileMoneyAccount


class ManualPaymentForm(forms.Form):
    account = forms.ModelChoiceField(
        label=_("Opérateur utilisé"),
        queryset=MobileMoneyAccount.objects.filter(is_active=True),
        empty_label=None,
        widget=forms.RadioSelect,
    )
    payer_phone = forms.CharField(label=_("Ton numéro Mobile Money"), max_length=30)
    reference = forms.CharField(
        label=_("Référence de la transaction (reçue par SMS)"),
        max_length=60,
        help_text=_("Exemple : CI231204.1530.A12345"),
    )

    def clean_payer_phone(self):
        digits = re.sub(r"\D", "", self.cleaned_data["payer_phone"])
        if len(digits) < 8:
            raise forms.ValidationError(_("Numéro de téléphone invalide."))
        return digits

    def clean_reference(self):
        reference = self.cleaned_data["reference"].strip().upper()
        if len(reference) < 5:
            raise forms.ValidationError(_("Référence trop courte : recopie-la depuis le SMS de confirmation."))
        if CorrectionPurchase.objects.filter(reference__iexact=reference).exists():
            raise forms.ValidationError(_("Cette référence a déjà été utilisée."))
        return reference
