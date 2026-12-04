"""Intégration CinetPay (Mobile Money et carte) — API de paiement v2.

Documentation : https://docs.cinetpay.com/api/1.0-fr/checkout/initialisation
Le statut d'un paiement est toujours relu auprès de CinetPay
(/v2/payment/check) : une notification reçue n'est jamais crue sur parole.
"""

import hashlib
import hmac
import json
import logging
import urllib.error
import urllib.request

from django.conf import settings

from .base import PaymentError, PaymentProvider, PaymentStatus

logger = logging.getLogger(__name__)

API_BASE = "https://api-checkout.cinetpay.com/v2"
TIMEOUT_SECONDS = 20

# Champs de la notification, dans l'ordre exigé pour le jeton x-token.
TOKEN_FIELDS = (
    "cpm_site_id", "cpm_trans_id", "cpm_trans_date", "cpm_amount", "cpm_currency",
    "signature", "payment_method", "cel_phone_num", "cpm_phone_prefixe", "cpm_language",
    "cpm_version", "cpm_payment_config", "cpm_page_action", "cpm_custom", "cpm_designation",
    "cpm_error_message",
)


class CinetPayProvider(PaymentProvider):
    name = "cinetpay"

    def __init__(self, api_key=None, site_id=None, secret_key=None):
        self.api_key = api_key if api_key is not None else settings.CINETPAY_API_KEY
        self.site_id = site_id if site_id is not None else settings.CINETPAY_SITE_ID
        self.secret_key = secret_key if secret_key is not None else settings.CINETPAY_SECRET_KEY

    @property
    def is_configured(self):
        return bool(self.api_key and self.site_id)

    def _post(self, path, payload):
        request = urllib.request.Request(
            f"{API_BASE}{path}",
            data=json.dumps(payload).encode("utf-8"),
            headers={"Content-Type": "application/json", "User-Agent": "TchadExam/1.0"},
            method="POST",
        )
        try:
            with urllib.request.urlopen(request, timeout=TIMEOUT_SECONDS) as response:
                return json.loads(response.read().decode("utf-8"))
        except urllib.error.HTTPError as error:
            # CinetPay renvoie aussi ses erreurs métier en JSON.
            try:
                return json.loads(error.read().decode("utf-8"))
            except ValueError:
                raise PaymentError(f"CinetPay a répondu {error.code}.") from error
        except (urllib.error.URLError, TimeoutError, ValueError) as error:
            raise PaymentError("CinetPay est injoignable pour le moment.") from error

    def create_payment(self, transaction, return_url, notify_url, customer=None):
        if not self.is_configured:
            raise PaymentError("Le paiement CinetPay n'est pas configuré.")
        customer = customer or {}
        payload = {
            "apikey": self.api_key,
            "site_id": self.site_id,
            "transaction_id": transaction.provider_reference,
            "amount": int(transaction.amount),
            "currency": settings.CINETPAY_CURRENCY,
            "description": getattr(transaction, "description", None) or f"Abonnement {transaction.plan.name}"[:100],
            "notify_url": notify_url,
            "return_url": return_url,
            "channels": settings.CINETPAY_CHANNELS,
            "lang": customer.get("lang", "fr"),
            "customer_id": str(transaction.user_id),
            "customer_name": customer.get("last_name", ""),
            "customer_surname": customer.get("first_name", ""),
            "customer_email": customer.get("email", ""),
            "customer_phone_number": customer.get("phone", ""),
        }
        data = self._post("/payment", payload)
        if str(data.get("code")) != "201":
            logger.warning("CinetPay init refusée : %s %s", data.get("code"), data.get("message"))
            raise PaymentError(data.get("description") or data.get("message") or "Paiement refusé par CinetPay.")
        payment_url = (data.get("data") or {}).get("payment_url")
        if not payment_url:
            raise PaymentError("CinetPay n'a pas renvoyé de lien de paiement.")
        return payment_url

    def check_status(self, transaction):
        data = self._post(
            "/payment/check",
            {"apikey": self.api_key, "site_id": self.site_id, "transaction_id": transaction.provider_reference},
        )
        status = str((data.get("data") or {}).get("status", "")).upper()
        code = str(data.get("code"))
        if code == "00" and status == "ACCEPTED":
            amount = (data.get("data") or {}).get("amount")
            if amount is not None and int(float(amount)) < int(transaction.amount):
                logger.error("Montant CinetPay incohérent pour %s : %s", transaction.provider_reference, amount)
                return PaymentStatus.FAILED
            return PaymentStatus.SUCCEEDED
        if status in {"REFUSED", "CANCELED", "CANCELLED", "FAILED"}:
            return PaymentStatus.FAILED
        return PaymentStatus.PENDING

    def verify_webhook(self, payload, signature):
        """Vérifie le jeton x-token (HMAC-SHA256) quand la clé secrète est définie."""
        if not self.secret_key:
            return True
        if not signature:
            return False
        message = "".join(str(payload.get(field, "")) for field in TOKEN_FIELDS)
        expected = hmac.new(self.secret_key.encode(), message.encode(), hashlib.sha256).hexdigest()
        return hmac.compare_digest(expected, signature)
