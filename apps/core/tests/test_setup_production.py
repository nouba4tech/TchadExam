from django.core.management import call_command

from apps.accounts.models import User
from apps.payments.models import MobileMoneyAccount


def test_setup_creates_admin_and_accounts(db, monkeypatch):
    monkeypatch.setenv("ADMIN_USERNAME", "patron")
    monkeypatch.setenv("ADMIN_EMAIL", "patron@example.com")
    monkeypatch.setenv("ADMIN_PASSWORD", "mot-de-passe-solide-1")
    monkeypatch.setenv(
        "MOBILE_MONEY_ACCOUNTS",
        "Airtel Money|66000000|Ali Mahamat|*211# ; Moov Money|99000000|Ali Mahamat",
    )
    call_command("setup_production")
    call_command("setup_production")  # idempotent
    admin = User.objects.get(username="patron")
    assert admin.is_superuser and admin.check_password("mot-de-passe-solide-1")
    assert list(MobileMoneyAccount.objects.values_list("operator", "number", "is_active")) == [
        ("Airtel Money", "66000000", True), ("Moov Money", "99000000", True),
    ]

    monkeypatch.setenv("MOBILE_MONEY_ACCOUNTS", "Moov Money|99000000|Ali Mahamat")
    call_command("setup_production")
    assert not MobileMoneyAccount.objects.get(number="66000000").is_active


def test_setup_without_variables_does_nothing(db, monkeypatch):
    for name in ("ADMIN_USERNAME", "ADMIN_PASSWORD", "MOBILE_MONEY_ACCOUNTS"):
        monkeypatch.delenv(name, raising=False)
    call_command("setup_production")
    assert not User.objects.exists() and not MobileMoneyAccount.objects.exists()


def test_icons_are_single_closed_svg():
    from apps.core.icons import ICONS
    from apps.core.templatetags.core_tags import icon

    for name in ICONS:
        html = str(icon(name))
        assert html.count("<svg") == 1 and html.count("</svg>") == 1, name
