from django.contrib import admin

from .models import Plan, Subscription, Transaction


@admin.register(Plan)
class PlanAdmin(admin.ModelAdmin):
    list_display = ("name", "price", "duration_days", "is_active")
    list_editable = ("is_active",)


@admin.register(Subscription)
class SubscriptionAdmin(admin.ModelAdmin):
    list_display = ("user", "plan", "starts_at", "ends_at", "is_active")
    list_filter = ("is_active", "plan")
    search_fields = ("user__username", "user__email")
    raw_id_fields = ("user", "transaction")


@admin.register(Transaction)
class TransactionAdmin(admin.ModelAdmin):
    list_display = ("provider_reference", "user", "plan", "amount", "provider", "status", "paid_at", "created_at")
    list_filter = ("status", "provider", "plan")
    search_fields = ("provider_reference", "user__username", "user__email")
    raw_id_fields = ("user",)
    readonly_fields = ("provider_reference", "paid_at")


from django.utils.html import format_html  # noqa: E402

from .models import CorrectionPurchase, MobileMoneyAccount  # noqa: E402
from .services import reject_purchase, validate_purchase  # noqa: E402


@admin.register(MobileMoneyAccount)
class MobileMoneyAccountAdmin(admin.ModelAdmin):
    list_display = ("operator", "number", "holder_name", "is_active", "order")
    list_editable = ("is_active", "order")


@admin.register(CorrectionPurchase)
class CorrectionPurchaseAdmin(admin.ModelAdmin):
    list_display = (
        "created_at", "status_badge", "reference", "amount", "account", "payer_phone", "user", "paper", "method",
    )
    list_filter = ("status", "method", "account")
    search_fields = ("reference", "payer_phone", "user__username", "user__email", "paper__title")
    raw_id_fields = ("user", "paper")
    readonly_fields = ("validated_at", "validated_by")
    actions = ("validate", "reject")
    list_per_page = 50

    @admin.display(description="statut", ordering="status")
    def status_badge(self, obj):
        colors = {"pending": "#b26a00", "succeeded": "#18764d", "rejected": "#a4261a", "failed": "#a4261a"}
        return format_html('<strong style="color:{}">{}</strong>', colors.get(obj.status, "#333"), obj.get_status_display())

    @admin.action(description="✅ Valider : paiement reçu sur mon téléphone")
    def validate(self, request, queryset):
        count = sum(validate_purchase(purchase, request.user) for purchase in queryset.select_related("user", "paper"))
        self.message_user(request, f"{count} paiement(s) validé(s) : les corrigés sont débloqués.")

    @admin.action(description="❌ Refuser : paiement introuvable")
    def reject(self, request, queryset):
        count = sum(reject_purchase(purchase, request.user) for purchase in queryset.select_related("user", "paper"))
        self.message_user(request, f"{count} demande(s) refusée(s).")

    def changelist_view(self, request, extra_context=None):
        # Par défaut, n'afficher que les paiements à traiter.
        if not request.GET and request.method == "GET":
            from django.http import HttpResponseRedirect

            return HttpResponseRedirect(f"{request.path}?status__exact=pending")
        return super().changelist_view(request, extra_context)
