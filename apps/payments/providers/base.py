from abc import ABC, abstractmethod


class PaymentError(Exception):
    """Erreur affichable à l'utilisateur lors d'un paiement."""


class PaymentStatus:
    PENDING = "pending"
    SUCCEEDED = "succeeded"
    FAILED = "failed"


class PaymentProvider(ABC):
    name = ""
    is_configured = False

    @abstractmethod
    def create_payment(self, transaction, return_url, notify_url, customer=None):
        """Create a payment with a provider and return its checkout URL."""

    @abstractmethod
    def check_status(self, transaction):
        """Ask the provider for the authoritative status (a PaymentStatus value)."""

    @abstractmethod
    def verify_webhook(self, payload, signature):
        """Return True when a provider notification is authentic."""
