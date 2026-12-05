import secrets
from datetime import timedelta

from django.db import transaction as db_transaction
from django.utils import timezone

from .models import Subscription, Transaction
from .providers import PaymentStatus


def new_reference():
    return f"TE{timezone.now():%y%m%d}{secrets.token_hex(5).upper()}"


def active_subscription(user):
    if not user.is_authenticated:
        return None
    return (
        Subscription.objects.filter(user=user, is_active=True, ends_at__gt=timezone.now())
        .select_related("plan")
        .order_by("-ends_at")
        .first()
    )


def create_transaction(user, plan, provider):
    return Transaction.objects.create(
        user=user,
        plan=plan,
        amount=plan.price,
        provider=provider.name,
        provider_reference=new_reference(),
    )


def confirm_transaction(transaction, provider):
    """Relit le statut auprès du prestataire et active l'abonnement une seule fois."""
    if transaction.status != Transaction.Status.PENDING:
        return transaction.status
    status = provider.check_status(transaction)
    if status == PaymentStatus.PENDING:
        return status
    with db_transaction.atomic():
        locked = Transaction.objects.select_for_update().get(pk=transaction.pk)
        if locked.status != Transaction.Status.PENDING:
            return locked.status
        if status == PaymentStatus.SUCCEEDED:
            now = timezone.now()
            locked.status = Transaction.Status.SUCCEEDED
            locked.paid_at = now
            locked.save(update_fields=["status", "paid_at", "updated_at"])
            current = active_subscription(locked.user)
            # Un réabonnement prolonge l'accès en cours au lieu de l'écraser.
            starts_at = current.ends_at if current else now
            Subscription.objects.create(
                user=locked.user,
                plan=locked.plan,
                starts_at=starts_at,
                ends_at=starts_at + timedelta(days=locked.plan.duration_days),
                is_active=True,
                transaction=locked,
            )
        else:
            locked.status = Transaction.Status.FAILED
            locked.save(update_fields=["status", "updated_at"])
    transaction.refresh_from_db()
    return transaction.status


def confirm_correction_purchase(purchase, provider):
    """Équivalent de confirm_transaction pour un corrigé payé via CinetPay."""
    from .models import CorrectionPurchase

    if purchase.status != CorrectionPurchase.Status.PENDING:
        return purchase.status
    status = provider.check_status(purchase)
    if status == PaymentStatus.PENDING:
        return status
    with db_transaction.atomic():
        locked = CorrectionPurchase.objects.select_for_update().get(pk=purchase.pk)
        if locked.status == CorrectionPurchase.Status.PENDING:
            if status == PaymentStatus.SUCCEEDED:
                locked.status = CorrectionPurchase.Status.SUCCEEDED
                locked.validated_at = timezone.now()
            else:
                locked.status = CorrectionPurchase.Status.FAILED
            locked.save(update_fields=["status", "validated_at", "updated_at"])
            changed = True
        else:
            changed = False
    purchase.refresh_from_db()
    if changed:
        # Paiement automatique : le propriétaire est prévenu, l'élève aussi, sans intervention.
        succeeded = purchase.status == CorrectionPurchase.Status.SUCCEEDED
        alert_online_payment(purchase, succeeded)
        if succeeded:
            _notify_buyer(purchase, accepted=True)
    return purchase.status


def validate_purchase(purchase, staff_user):
    from .models import CorrectionPurchase

    if purchase.status == CorrectionPurchase.Status.SUCCEEDED:
        return False
    purchase.status = CorrectionPurchase.Status.SUCCEEDED
    purchase.validated_at = timezone.now()
    purchase.validated_by = staff_user
    purchase.save(update_fields=["status", "validated_at", "validated_by", "updated_at"])
    _notify_buyer(purchase, accepted=True)
    return True


def reject_purchase(purchase, staff_user, note=""):
    from .models import CorrectionPurchase

    if purchase.status != CorrectionPurchase.Status.PENDING:
        return False
    purchase.status = CorrectionPurchase.Status.REJECTED
    purchase.validated_by = staff_user
    purchase.note = note or purchase.note
    purchase.save(update_fields=["status", "validated_by", "note", "updated_at"])
    _notify_buyer(purchase, accepted=False)
    return True


def _notify_buyer(purchase, accepted):
    from django.core.mail import send_mail

    if not purchase.user.email:
        return
    if accepted:
        subject = "Ton corrigé est débloqué"
        body = f"Ton paiement ({purchase.reference}) est validé. Le corrigé de « {purchase.paper.title} » est disponible dans ton compte."
    else:
        subject = "Paiement non retrouvé"
        body = (
            f"Nous n'avons pas retrouvé ton paiement ({purchase.reference}) pour « {purchase.paper.title} ». "
            "Vérifie la référence reçue par SMS et refais la demande."
        )
    send_mail(subject, body, None, [purchase.user.email], fail_silently=True)


def alert_online_payment(purchase, succeeded):
    """E-mail au propriétaire après un paiement en ligne (réussi ou échoué)."""
    from django.conf import settings
    from django.core.mail import send_mail

    if not settings.PAYMENT_ALERT_EMAIL:
        return
    state = "réussi" if succeeded else "échoué"
    send_mail(
        f"Paiement {state} : {purchase.amount} F — {purchase.reference}",
        (
            f"Paiement {state}.\nÉlève : {purchase.user} ({purchase.user.email})\n"
            f"Montant : {purchase.amount} F\nCorrigé : {purchase.paper.title}\n"
            f"Référence : {purchase.reference}\n"
            + ("Le corrigé a été débloqué automatiquement." if succeeded else "Aucun accès n'a été donné.")
        ),
        None,
        [settings.PAYMENT_ALERT_EMAIL],
        fail_silently=True,
    )


def alert_new_manual_payment(purchase):
    from django.conf import settings
    from django.core.mail import send_mail

    if not settings.PAYMENT_ALERT_EMAIL:
        return
    send_mail(
        f"Paiement à valider : {purchase.amount} F — {purchase.reference}",
        (
            f"{purchase.user} déclare avoir envoyé {purchase.amount} F via {purchase.account} "
            f"depuis le {purchase.payer_phone}.\nRéférence : {purchase.reference}\n"
            f"Corrigé : {purchase.paper.title}\n\nValide-le dans l'admin : Paiements › Achats de corrigés."
        ),
        None,
        [settings.PAYMENT_ALERT_EMAIL],
        fail_silently=True,
    )
