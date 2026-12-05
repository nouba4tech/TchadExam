import logging

from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.http import HttpResponse, HttpResponseBadRequest
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse
from django.utils.translation import get_language, gettext as _
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_http_methods, require_POST

from django.conf import settings
from django.db import IntegrityError

from apps.exams.models import ExamPaper

from .access import can_view_correction
from .forms import ManualPaymentForm
from .models import CorrectionPurchase, Plan, Transaction
from .providers import PaymentError, get_provider
from .services import (
    active_subscription,
    alert_new_manual_payment,
    confirm_correction_purchase,
    confirm_transaction,
    create_transaction,
    new_reference,
)

logger = logging.getLogger(__name__)


def plans(request):
    provider = get_provider()
    plan_list = list(Plan.objects.filter(is_active=True).order_by("duration_days", "price"))
    base = next((p for p in plan_list if p.duration_days <= 31), None)
    for plan in plan_list:
        months = max(1, round(plan.duration_days / 30))  # 30, 90, 180, 365 jours -> 1, 3, 6, 12 mois
        plan.monthly = round(plan.price / months)
        full = base.price * months if base else 0
        plan.saving = round(full - plan.price) if base and full > plan.price else 0
    return render(
        request,
        "payments/plans.html",
        {
            "plans": plan_list,
            "correction_count": ExamPaper.objects.filter(is_published=True).exclude(correction_text="").count(),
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
        purchase = CorrectionPurchase.objects.filter(
            reference=reference, method=CorrectionPurchase.Method.CINETPAY
        ).first()
        if purchase is None:
            return HttpResponse(status=404)
        try:
            confirm_correction_purchase(purchase, provider)
        except PaymentError:
            logger.exception("Vérification CinetPay impossible pour %s", reference)
            return HttpResponse(status=503)
        return HttpResponse("OK")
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


def _purchasable_paper(pk):
    return get_object_or_404(
        ExamPaper, pk=pk, is_published=True, exam__is_published=True, correction_is_premium=True
    )


@login_required
@require_POST
def buy_correction_manual(request, paper_id):
    paper = _purchasable_paper(paper_id)
    if can_view_correction(request.user, paper):
        return redirect("exams:correction", pk=paper.pk)
    form = ManualPaymentForm(request.POST)
    if not form.is_valid():
        for errors in form.errors.values():
            for error in errors:
                messages.error(request, error)
        return redirect("exams:correction", pk=paper.pk)
    try:
        purchase = CorrectionPurchase.objects.create(
            user=request.user,
            paper=paper,
            amount=settings.CORRECTION_PRICE,
            method=CorrectionPurchase.Method.MANUAL,
            account=form.cleaned_data["account"],
            payer_phone=form.cleaned_data["payer_phone"],
            reference=form.cleaned_data["reference"],
        )
    except IntegrityError:
        messages.error(request, _("Cette référence a déjà été utilisée."))
        return redirect("exams:correction", pk=paper.pk)
    alert_new_manual_payment(purchase)
    messages.success(
        request,
        _("Merci ! Ton paiement est en cours de vérification. Le corrigé s’ouvrira dès sa validation."),
    )
    return redirect("exams:correction", pk=paper.pk)


@login_required
@require_POST
def buy_correction_online(request, paper_id):
    paper = _purchasable_paper(paper_id)
    if can_view_correction(request.user, paper):
        return redirect("exams:correction", pk=paper.pk)
    provider = get_provider()
    if not provider.is_configured:
        messages.error(request, _("Le paiement automatique n’est pas encore disponible."))
        return redirect("exams:correction", pk=paper.pk)
    purchase = CorrectionPurchase.objects.create(
        user=request.user,
        paper=paper,
        amount=settings.CORRECTION_PRICE,
        method=CorrectionPurchase.Method.CINETPAY,
        reference=new_reference(),
    )
    user = request.user
    profile = getattr(user, "profile", None)
    try:
        payment_url = provider.create_payment(
            purchase,
            return_url=request.build_absolute_uri(reverse("payments:correction_return", args=[purchase.reference])),
            notify_url=request.build_absolute_uri(reverse("payments:notify")),
            customer={
                "first_name": user.first_name,
                "last_name": user.last_name or user.username,
                "email": user.email,
                "phone": getattr(profile, "phone", "") if profile else "",
            },
        )
    except PaymentError as error:
        purchase.status = CorrectionPurchase.Status.FAILED
        purchase.save(update_fields=["status", "updated_at"])
        messages.error(request, _("Le paiement n’a pas pu démarrer : %(error)s") % {"error": error})
        return redirect("exams:correction", pk=paper.pk)
    return redirect(payment_url)


@csrf_exempt
@require_http_methods(["GET", "POST"])
def correction_return(request, reference):
    purchase = get_object_or_404(CorrectionPurchase, reference=reference, method=CorrectionPurchase.Method.CINETPAY)
    if purchase.status == CorrectionPurchase.Status.PENDING:
        try:
            confirm_correction_purchase(purchase, get_provider())
        except PaymentError:
            pass
    if purchase.status == CorrectionPurchase.Status.SUCCEEDED:
        messages.success(request, _("Paiement confirmé : bonne révision !"))
    elif purchase.status == CorrectionPurchase.Status.PENDING:
        messages.info(request, _("Paiement en cours de confirmation. Actualise la page dans un instant."))
    else:
        messages.error(request, _("Le paiement n’a pas abouti. Aucun montant n’a été validé."))
    return redirect("exams:correction", pk=purchase.paper_id)


@login_required
def my_purchases(request):
    purchases = CorrectionPurchase.objects.filter(user=request.user).select_related("paper", "paper__exam")
    return render(request, "payments/my_purchases.html", {"purchases": purchases})
