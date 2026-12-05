from decimal import Decimal
from unittest import mock

import pytest
from django.urls import reverse

from apps.accounts.models import User
from apps.payments.models import Plan, Subscription, Transaction
from apps.payments.providers import PaymentStatus
from apps.payments.providers.cinetpay import CinetPayProvider


@pytest.fixture
def plan(db):
    return Plan.objects.create(name="Mensuel", price=Decimal("2000"), duration_days=30)


@pytest.fixture
def user(db):
    return User.objects.create_user(username="eleve", email="eleve@example.com", password="pass-123456")


@pytest.fixture
def cinetpay(settings):
    settings.CINETPAY_API_KEY = "key"
    settings.CINETPAY_SITE_ID = "123"
    settings.CINETPAY_SECRET_KEY = ""


def test_checkout_without_keys_shows_disabled_page(client, user, plan, settings):
    settings.CINETPAY_API_KEY = ""
    client.force_login(user)
    response = client.post(reverse("payments:checkout", args=[plan.pk]))
    assert response.status_code == 200
    assert not Transaction.objects.exists()


def test_checkout_redirects_to_cinetpay(client, user, plan, cinetpay):
    client.force_login(user)
    with mock.patch.object(
        CinetPayProvider, "_post", return_value={"code": "201", "data": {"payment_url": "https://pay.example/x"}}
    ) as post:
        response = client.post(reverse("payments:checkout", args=[plan.pk]))
    assert response.status_code == 302
    assert response["Location"] == "https://pay.example/x"
    transaction = Transaction.objects.get()
    payload = post.call_args.args[1]
    assert payload["transaction_id"] == transaction.provider_reference
    assert payload["amount"] == 2000
    assert payload["notify_url"].endswith(reverse("payments:notify"))


def test_checkout_requires_login(client, plan):
    response = client.post(reverse("payments:checkout", args=[plan.pk]))
    assert response.status_code == 302
    assert "connexion" in response["Location"]


def test_notification_activates_subscription_once(client, user, plan, cinetpay):
    transaction = Transaction.objects.create(
        user=user, plan=plan, amount=plan.price, provider="cinetpay", provider_reference="TEREF1"
    )
    accepted = {"code": "00", "data": {"status": "ACCEPTED", "amount": "2000"}}
    with mock.patch.object(CinetPayProvider, "_post", return_value=accepted):
        assert client.post(reverse("payments:notify"), {"cpm_trans_id": "TEREF1"}).status_code == 200
        assert client.post(reverse("payments:notify"), {"cpm_trans_id": "TEREF1"}).status_code == 200
    transaction.refresh_from_db()
    assert transaction.status == Transaction.Status.SUCCEEDED
    subscription = Subscription.objects.get()
    assert subscription.is_active and (subscription.ends_at - subscription.starts_at).days == 30


def test_underpaid_notification_is_rejected(client, user, plan, cinetpay):
    Transaction.objects.create(user=user, plan=plan, amount=plan.price, provider="cinetpay", provider_reference="TEREF2")
    with mock.patch.object(
        CinetPayProvider, "_post", return_value={"code": "00", "data": {"status": "ACCEPTED", "amount": "5"}}
    ):
        client.post(reverse("payments:notify"), {"cpm_trans_id": "TEREF2"})
    assert Transaction.objects.get().status == Transaction.Status.FAILED
    assert not Subscription.objects.exists()


def test_notification_with_bad_token_is_refused(client, user, plan, cinetpay, settings):
    settings.CINETPAY_SECRET_KEY = "secret"
    Transaction.objects.create(user=user, plan=plan, amount=plan.price, provider="cinetpay", provider_reference="TEREF3")
    response = client.post(reverse("payments:notify"), {"cpm_trans_id": "TEREF3"}, HTTP_X_TOKEN="faux")
    assert response.status_code == 403
    assert Transaction.objects.get().status == Transaction.Status.PENDING


def test_return_page_shows_pending_then_success(client, user, plan, cinetpay):
    Transaction.objects.create(user=user, plan=plan, amount=plan.price, provider="cinetpay", provider_reference="TEREF4")
    url = reverse("payments:return", args=["TEREF4"])
    with mock.patch.object(CinetPayProvider, "_post", return_value={"code": "662", "data": {"status": "WAITING_FOR_CUSTOMER"}}):
        assert "payments/pending.html" in [t.name for t in client.get(url).templates]
    with mock.patch.object(CinetPayProvider, "check_status", return_value=PaymentStatus.SUCCEEDED):
        assert "payments/success.html" in [t.name for t in client.get(url).templates]


def test_renewal_extends_current_subscription(client, user, plan, cinetpay):
    accepted = {"code": "00", "data": {"status": "ACCEPTED", "amount": "2000"}}
    for ref in ("TEA", "TEB"):
        Transaction.objects.create(user=user, plan=plan, amount=plan.price, provider="cinetpay", provider_reference=ref)
        with mock.patch.object(CinetPayProvider, "_post", return_value=accepted):
            client.post(reverse("payments:notify"), {"cpm_trans_id": ref})
    first, second = Subscription.objects.order_by("starts_at")
    assert second.starts_at == first.ends_at


def test_default_plans_created_and_listed_with_monthly_price(client, db):
    from django.core.management import call_command

    from apps.payments.models import Plan

    call_command("setup_production")
    call_command("setup_production")
    assert list(Plan.objects.order_by("duration_days").values_list("name", "price", "duration_days")) == [
        ("Mensuel", 2000, 30), ("3 mois", 5000, 90), ("6 mois", 9000, 180), ("1 an", 15000, 365),
    ]
    from apps.core.templatetags.core_tags import french_number

    content = client.get("/abonnements/").content.decode()
    assert french_number(15000) in content and "Meilleur prix" in content
    assert f"{french_number(1250)} F par mois" in content
