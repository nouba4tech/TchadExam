from django.urls import path

from . import views

app_name = "payments"
urlpatterns = [
    path("", views.plans, name="plans"),
    path("payer/<int:plan_id>/", views.checkout, name="checkout"),
    path("notification/", views.notify, name="notify"),
    path("retour/<str:reference>/", views.payment_return, name="return"),
    path("corrige/<int:paper_id>/mobile-money/", views.buy_correction_manual, name="buy_correction_manual"),
    path("corrige/<int:paper_id>/en-ligne/", views.buy_correction_online, name="buy_correction_online"),
    path("corrige/retour/<str:reference>/", views.correction_return, name="correction_return"),
    path("mes-achats/", views.my_purchases, name="my_purchases"),
]
