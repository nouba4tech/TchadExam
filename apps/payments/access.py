from django.contrib import messages
from django.shortcuts import redirect
from django.utils.translation import gettext as _

from .services import active_subscription


def has_premium_access(user):
    """Abonnement actif, ou membre de l'équipe (pour relire les contenus)."""
    if not user.is_authenticated:
        return False
    return user.is_staff or active_subscription(user) is not None


def premium_required_response(request):
    messages.info(request, _("Ce contenu est réservé aux abonnés. Choisis une formule pour y accéder."))
    return redirect("payments:plans")
