from .base import PaymentProvider


class MobileMoneyProvider(PaymentProvider):
    def create_payment(self, transaction, return_url):
        raise NotImplementedError("Configurez un prestataire Mobile Money avant d'activer le paiement.")

    def verify_webhook(self, payload, signature):
        raise NotImplementedError("La vérification du webhook doit être implémentée par le prestataire.")
