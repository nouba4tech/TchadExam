import logging

from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.http import HttpResponse, HttpResponseBadRequest
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse
from django.utils.translation import get_language, gettext as _
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_http_methods, require_POST

from .models import Plan, Transaction
from .providers import PaymentError, get_provider
from .services import active_subscription, confirm_transaction, create_transaction

logger = logging.getLogger(__name__)


def plans(request):
    provider = get_provider()
    return render(
        request,
        "payments/plans.html",
        {
            "plans": Plan.objects.filter(is_active=True).order_by("price"),
            "payments_enabled": provider.is_configured,
            "subscription": active_subscription(request.user),
        },
    )


@login_required
@require_POST
def checkout(request, plan_id):
    plan = get_object_or_404(Plan, pk=plan_id, is_active=True)
    provider = get_provider()
    if not provider.is_configured:
        return render(request, "payments/checkout.html", {"plan": plan, "payments_enabled": False})
    transaction = create_transaction(request.user, plan, provider)
    user = request.user
    profile = getattr(user, "profile", None)
    customer = {
        "first_name": user.first_name,
        "last_name": user.last_name or user.username,
        "email": user.email,
        "phone": getattr(profile, "phone", "") if profile else "",
        "lang": "en" if (get_language() or "fr").startswith("en") else "fr",
    }
    try:
        payment_url = provider.create_payment(
            transaction,
            return_url=request.build_absolute_uri(reverse("payments:return", args=[transaction.provider_reference])),
            notify_url=request.build_absolute_uri(reverse("payments:notify")),
            customer=customer,
        )
    except PaymentError as error:
        transaction.status = Transaction.Status.FAILED
        transaction.save(update_fields=["status", "updated_at"])
        messages.error(request, _("Le paiement n’a pas pu démarrer : %(error)s") % {"error": error})
        return redirect("payments:plans")
    return redirect(payment_url)


@csrf_exempt
@require_http_methods(["GET", "POST"])
def notify(request):
    """Notification serveur à serveur de CinetPay (aussi appelée en GET pour tester l'URL)."""
    if request.method == "GET":
        return HttpResponse("OK")
    reference = request.POST.get("cpm_trans_id", "")
    provider = get_provider()
    if not reference:
        return HttpResponseBadRequest("cpm_trans_id manquant")
    if not provider.verify_webhook(request.POST, request.headers.get("x-token", "")):
        logger.warning("Notification CinetPay au jeton invalide pour %s", reference)
        return HttpResponse(status=403)
    transaction = Transaction.objects.filter(provider_reference=reference).first()
    if transaction is None:
        return HttpResponse(status=404)
    try:
        confirm_transaction(transaction, provider)
    except PaymentError:
        logger.exception("Vérification CinetPay impossible pour %s", reference)
        return HttpResponse(status=503)
    return HttpResponse("OK")


@csrf_exempt
@require_http_methods(["GET", "POST"])
def payment_return(request, reference):
    """Page de retour après paiement (CinetPay peut y revenir en POST)."""
    transaction = get_object_or_404(Transaction, provider_reference=reference)
    status = transaction.status
    if status == Transaction.Status.PENDING:
        try:
            status = confirm_transaction(transaction, get_provider())
        except PaymentError:
            status = Transaction.Status.PENDING
    template = {
        Transaction.Status.SUCCEEDED: "payments/success.html",
        Transaction.Status.FAILED: "payments/failed.html",
    }.get(status, "payments/pending.html")
    return render(request, template, {"transaction": transaction})
