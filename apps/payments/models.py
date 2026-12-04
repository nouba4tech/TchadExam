from django.conf import settings
from django.db import models

from apps.core.models import TimeStampedModel


class Plan(TimeStampedModel):
    name = models.CharField("nom", max_length=100, unique=True)
    description = models.TextField("description", blank=True)
    price = models.DecimalField("prix (XAF)", max_digits=10, decimal_places=0)
    duration_days = models.PositiveSmallIntegerField("durée (jours)", default=30)
    is_active = models.BooleanField("actif", default=True)

    def __str__(self):
        return self.name


class Subscription(TimeStampedModel):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="subscriptions")
    plan = models.ForeignKey(Plan, on_delete=models.PROTECT, related_name="subscriptions")
    starts_at = models.DateTimeField("commence le")
    ends_at = models.DateTimeField("se termine le")
    is_active = models.BooleanField("actif", default=False)
    transaction = models.OneToOneField(
        "Transaction", on_delete=models.SET_NULL, null=True, blank=True, related_name="subscription"
    )

    class Meta:
        ordering = ["-ends_at"]

    def __str__(self):
        return f"{self.user} — {self.plan} (jusqu'au {self.ends_at:%d/%m/%Y})"


class Transaction(TimeStampedModel):
    class Status(models.TextChoices):
        PENDING = "pending", "En attente"
        SUCCEEDED = "succeeded", "Réussie"
        FAILED = "failed", "Échouée"

    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT, related_name="transactions")
    plan = models.ForeignKey(Plan, on_delete=models.PROTECT, related_name="transactions")
    amount = models.DecimalField("montant (XAF)", max_digits=10, decimal_places=0)
    provider = models.CharField("prestataire", max_length=40)
    provider_reference = models.CharField("référence prestataire", max_length=120, blank=True, db_index=True)
    status = models.CharField("statut", max_length=12, choices=Status.choices, default=Status.PENDING)
    paid_at = models.DateTimeField("payée le", null=True, blank=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return f"{self.provider_reference or self.pk} — {self.amount} XAF ({self.get_status_display()})"


class MobileMoneyAccount(TimeStampedModel):
    """Numéro sur lequel les élèves envoient leur paiement (validation manuelle)."""

    operator = models.CharField("opérateur", max_length=60, help_text="Ex. Airtel Money, Moov Money.")
    number = models.CharField("numéro de réception", max_length=30)
    holder_name = models.CharField("nom du titulaire", max_length=120, help_text="Nom affiché par l'opérateur au moment du transfert.")
    instructions = models.CharField(
        "instructions",
        max_length=255,
        blank=True,
        help_text="Ex. code USSD : *211# puis Transfert d'argent.",
    )
    is_active = models.BooleanField("actif", default=True)
    order = models.PositiveSmallIntegerField("ordre", default=0)

    class Meta:
        ordering = ["order", "operator"]
        verbose_name = "compte Mobile Money"
        verbose_name_plural = "comptes Mobile Money"

    def __str__(self):
        return f"{self.operator} — {self.number}"


class CorrectionPurchase(TimeStampedModel):
    class Method(models.TextChoices):
        MANUAL = "manual", "Mobile Money (validation manuelle)"
        CINETPAY = "cinetpay", "CinetPay (automatique)"

    class Status(models.TextChoices):
        PENDING = "pending", "En attente de validation"
        SUCCEEDED = "succeeded", "Validé"
        REJECTED = "rejected", "Refusé"
        FAILED = "failed", "Échoué"

    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT, related_name="correction_purchases")
    paper = models.ForeignKey("exams.ExamPaper", on_delete=models.PROTECT, related_name="purchases")
    amount = models.DecimalField("montant (XAF)", max_digits=10, decimal_places=0)
    method = models.CharField("mode", max_length=12, choices=Method.choices, default=Method.MANUAL)
    account = models.ForeignKey(
        MobileMoneyAccount, on_delete=models.SET_NULL, null=True, blank=True, verbose_name="compte crédité"
    )
    payer_phone = models.CharField("numéro de l'expéditeur", max_length=30, blank=True)
    reference = models.CharField(
        "référence de la transaction",
        max_length=120,
        unique=True,
        help_text="ID reçu par SMS (manuel) ou référence CinetPay.",
    )
    status = models.CharField("statut", max_length=12, choices=Status.choices, default=Status.PENDING)
    validated_at = models.DateTimeField("validé le", null=True, blank=True)
    validated_by = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True, related_name="+"
    )
    note = models.CharField("note interne", max_length=255, blank=True)

    class Meta:
        ordering = ["-created_at"]
        verbose_name = "achat de corrigé"
        verbose_name_plural = "achats de corrigés"

    def __str__(self):
        return f"{self.reference} — {self.user} — {self.paper}"

    @property
    def description(self):
        return f"Corrigé : {self.paper.title}"[:100]

    @property
    def provider_reference(self):
        return self.reference
