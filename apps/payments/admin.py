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
