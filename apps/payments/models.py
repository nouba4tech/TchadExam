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


class Transaction(TimeStampedModel):
    class Status(models.TextChoices):
        PENDING = "pending", "En attente"
        SUCCEEDED = "succeeded", "Réussie"
        FAILED = "failed", "Échouée"

    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT, related_name="transactions")
    plan = models.ForeignKey(Plan, on_delete=models.PROTECT, related_name="transactions")
    amount = models.DecimalField("montant (XAF)", max_digits=10, decimal_places=0)
    provider = models.CharField("prestataire", max_length=40)
    provider_reference = models.CharField("référence prestataire", max_length=120, blank=True)
    status = models.CharField("statut", max_length=12, choices=Status.choices, default=Status.PENDING)

    class Meta:
        ordering = ["-created_at"]
