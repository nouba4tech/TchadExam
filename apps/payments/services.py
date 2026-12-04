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
