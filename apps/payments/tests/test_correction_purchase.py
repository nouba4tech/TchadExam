from unittest import mock

import pytest
from django.contrib.admin.sites import site
from django.test import RequestFactory
from django.urls import reverse

from apps.accounts.models import User
from apps.catalog.models import Country, Level, Series, Subject
from apps.exams.models import Exam, ExamPaper
from apps.payments.admin import CorrectionPurchaseAdmin
from apps.payments.models import CorrectionPurchase, MobileMoneyAccount
from apps.payments.providers.cinetpay import CinetPayProvider

SECRET = "RÉPONSE SECRÈTE"


@pytest.fixture
def papers(db):
    country = Country.objects.create(name="Tchad", code="TD")
    level = Level.objects.create(name="Terminale", order=4)
    subject = Subject.objects.create(name="Mathématiques", slug="mathematiques")
    result = []
    for name in ("A4", "AB"):
        exam = Exam.objects.create(
            title=f"Bac {name}", country=country, level=level, year=2023, is_published=True,
            series=Series.objects.create(name=name, level=level),
        )
        result.append(ExamPaper.objects.create(
            exam=exam, subject=subject, title=f"Sujet {name}", bundled_file="papers/banque/x.pdf",
            correction_text=f"## Exercice 1\n\nIntroduction.\n\n{SECRET}", correction_is_premium=True,
            is_published=True,
        ))
    return result


@pytest.fixture
def account(db):
    return MobileMoneyAccount.objects.create(operator="Airtel Money", number="66000000", holder_name="Test")


@pytest.fixture
def user(db):
    return User.objects.create_user(username="eleve", email="eleve@example.com", password="pass-123456")


@pytest.fixture
def staff(db):
    return User.objects.create_user(username="admin", email="admin@example.com", password="pass-123456", is_staff=True)


def correction_url(paper):
    return reverse("exams:correction", args=[paper.pk])


def test_locked_correction_hides_answer_and_shows_price(client, papers, account, user):
    client.force_login(user)
    response = client.get(correction_url(papers[0]))
    assert response.status_code == 200
    assert SECRET.encode() not in response.content
    assert b"500" in response.content and b"66000000" in response.content


def test_anonymous_visitor_is_asked_to_log_in(client, papers, account):
    response = client.get(correction_url(papers[0]))
    assert SECRET.encode() not in response.content
    assert b"connexion" in response.content


def test_manual_payment_then_admin_validation_unlocks_all_series(client, papers, account, user, staff):
    client.force_login(user)
    response = client.post(
        reverse("payments:buy_correction_manual", args=[papers[0].pk]),
        {"account": account.pk, "payer_phone": "+235 66 12 34 56", "reference": "ci231204.a1b2"},
    )
    assert response.status_code == 302
    purchase = CorrectionPurchase.objects.get()
    assert purchase.status == "pending" and purchase.reference == "CI231204.A1B2" and purchase.amount == 500
    assert SECRET.encode() not in client.get(correction_url(papers[0])).content

    request = RequestFactory().post("/")
    request.user = staff
    request._messages = mock.MagicMock()
    CorrectionPurchaseAdmin(CorrectionPurchase, site).validate(request, CorrectionPurchase.objects.all())

    # Le même sujet rattaché à la série AB est débloqué aussi.
    for paper in papers:
        assert SECRET.encode() in client.get(correction_url(paper)).content


def test_reference_cannot_be_reused(client, papers, account, user):
    client.force_login(user)
    data = {"account": account.pk, "payer_phone": "66123456", "reference": "REF-12345"}
    client.post(reverse("payments:buy_correction_manual", args=[papers[0].pk]), data)
    other = User.objects.create_user(username="autre", email="autre@example.com", password="pass-123456")
    client.force_login(other)
    client.post(reverse("payments:buy_correction_manual", args=[papers[0].pk]), data)
    assert CorrectionPurchase.objects.count() == 1


def test_rejected_payment_keeps_correction_locked(client, papers, account, user, staff):
    client.force_login(user)
    client.post(
        reverse("payments:buy_correction_manual", args=[papers[0].pk]),
        {"account": account.pk, "payer_phone": "66123456", "reference": "FAUX-0001"},
    )
    request = RequestFactory().post("/")
    request.user = staff
    request._messages = mock.MagicMock()
    CorrectionPurchaseAdmin(CorrectionPurchase, site).reject(request, CorrectionPurchase.objects.all())
    assert CorrectionPurchase.objects.get().status == "rejected"
    assert SECRET.encode() not in client.get(correction_url(papers[0])).content


def test_staff_can_read_without_paying(client, papers, staff):
    client.force_login(staff)
    assert SECRET.encode() in client.get(correction_url(papers[0])).content


def test_online_payment_via_cinetpay_unlocks(client, papers, user, settings):
    settings.CINETPAY_API_KEY, settings.CINETPAY_SITE_ID, settings.CINETPAY_SECRET_KEY = "k", "1", ""
    client.force_login(user)
    with mock.patch.object(CinetPayProvider, "_post", return_value={"code": "201", "data": {"payment_url": "https://pay/x"}}):
        response = client.post(reverse("payments:buy_correction_online", args=[papers[0].pk]))
    assert response["Location"] == "https://pay/x"
    purchase = CorrectionPurchase.objects.get()
    with mock.patch.object(CinetPayProvider, "_post", return_value={"code": "00", "data": {"status": "ACCEPTED", "amount": "500"}}):
        client.post(reverse("payments:notify"), {"cpm_trans_id": purchase.reference})
    assert SECRET.encode() in client.get(correction_url(papers[1])).content


def test_import_corrections_command(tmp_path, papers):
    from django.core.management import call_command

    target = tmp_path / "x.md"
    target.write_text("## Nouveau corrigé", encoding="utf-8")
    ExamPaper.objects.update(bundled_file="papers/banque/x.pdf", correction_is_premium=False, correction_text="")
    call_command("import_corrections", dir=str(tmp_path))
    assert set(ExamPaper.objects.values_list("correction_text", "correction_is_premium")) == {("## Nouveau corrigé", True)}


def test_import_corrections_for_paper_outside_bank(tmp_path, papers):
    from django.core.management import call_command

    target = tmp_path / "papers" / "downloads" / "y.md"
    target.parent.mkdir(parents=True)
    target.write_text("## Hors banque", encoding="utf-8")
    ExamPaper.objects.filter(pk=papers[0].pk).update(bundled_file="papers/downloads/y.pdf")
    call_command("import_corrections", dir=str(tmp_path))
    assert ExamPaper.objects.get(pk=papers[0].pk).correction_text == "## Hors banque"


def test_formulas_are_kept_for_katex(client, papers, staff):
    ExamPaper.objects.filter(pk=papers[0].pk).update(
        correction_text="Soit $f(x)=e^x$.\n\n$$\n\\int_1^e x\\,dx\n$$"
    )
    client.force_login(staff)
    content = client.get(correction_url(papers[0])).content.decode()
    assert '<span class="arithmatex">\\(f(x)=e^x\\)</span>' in content
    assert '<div class="arithmatex">\\[' in content


def test_online_payment_emails_owner_and_hides_manual_option(client, papers, account, user, settings, mailoutbox):
    settings.CINETPAY_API_KEY, settings.CINETPAY_SITE_ID, settings.CINETPAY_SECRET_KEY = "k", "1", ""
    settings.PAYMENT_ALERT_EMAIL = "proprio@example.com"
    client.force_login(user)
    page = client.get(correction_url(papers[0])).content
    assert b"66000000" not in page  # pas de numéro à contacter
    with mock.patch.object(CinetPayProvider, "_post", return_value={"code": "201", "data": {"payment_url": "https://pay/x"}}):
        client.post(reverse("payments:buy_correction_online", args=[papers[0].pk]))
    purchase = CorrectionPurchase.objects.get()
    with mock.patch.object(CinetPayProvider, "_post", return_value={"code": "00", "data": {"status": "ACCEPTED", "amount": "500"}}):
        client.post(reverse("payments:notify"), {"cpm_trans_id": purchase.reference})
        client.post(reverse("payments:notify"), {"cpm_trans_id": purchase.reference})  # pas de double e-mail
    owner = [m for m in mailoutbox if m.to == ["proprio@example.com"]]
    assert len(owner) == 1 and "réussi" in owner[0].subject
