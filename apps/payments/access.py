from django.contrib import messages
from django.shortcuts import redirect
from django.utils.translation import gettext as _

from .services import active_subscription


def has_premium_access(user):
    """Abonnement actif, ou membre de l'équipe (pour relire les contenus)."""
    if not user.is_authenticated:
        return False
    return user.is_staff or active_subscription(user) is not None


def has_bought_correction(user, paper):
    from .models import CorrectionPurchase

    if not user.is_authenticated:
        return False
    return CorrectionPurchase.objects.filter(
        user=user,
        status=CorrectionPurchase.Status.SUCCEEDED,
        paper__in=paper.sibling_papers(),
    ).exists()


def can_view_correction(user, paper):
    """Corrigé gratuit, acheté (500 F), ou accès abonné/équipe."""
    if not paper.correction_is_premium:
        return True
    return has_premium_access(user) or has_bought_correction(user, paper)


def premium_required_response(request):
    messages.info(request, _("Ce contenu est réservé aux abonnés. Choisis une formule pour y accéder."))
    return redirect("payments:plans")
