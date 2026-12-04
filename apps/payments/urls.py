from django.urls import path

from . import views

app_name = "payments"
urlpatterns = [
    path("", views.plans, name="plans"),
    path("payer/<int:plan_id>/", views.checkout, name="checkout"),
    path("notification/", views.notify, name="notify"),
    path("retour/<str:reference>/", views.payment_return, name="return"),
]
