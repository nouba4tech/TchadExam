from .base import PaymentProvider


class CardProvider(PaymentProvider):
    def create_payment(self, transaction, return_url):
        raise NotImplementedError("Configurez un prestataire de paiement par carte.")

    def verify_webhook(self, payload, signature):
        raise NotImplementedError("La vérification du webhook doit être implémentée par le prestataire.")
