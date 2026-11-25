from abc import ABC, abstractmethod


class PaymentProvider(ABC):
    @abstractmethod
    def create_payment(self, transaction, return_url):
        """Create a payment with a provider and return its checkout URL."""

    @abstractmethod
    def verify_webhook(self, payload, signature):
        """Verify and normalize a provider webhook event."""
