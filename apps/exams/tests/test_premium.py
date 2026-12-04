from datetime import timedelta
from decimal import Decimal

import pytest
from django.urls import reverse
from django.utils import timezone

from apps.accounts.models import User
from apps.catalog.models import Country, Level, Subject
from apps.exams.models import Exam, ExamPaper, StudyResource
from apps.payments.models import Plan, Subscription


@pytest.fixture
def paper(db):
    exam = Exam.objects.create(
        title="Bac D", country=Country.objects.create(name="Tchad", code="TD"),
        level=Level.objects.create(name="Terminale", order=4), year=2014, is_published=True,
    )
    return ExamPaper.objects.create(
        exam=exam, subject=Subject.objects.create(name="Mathématiques", slug="mathematiques"),
        title="Sujet", bundled_file="papers/x.pdf", bundled_correction="papers/c.pdf",
        correction_is_premium=True, is_published=True,
    )


def subscribe(user):
    plan = Plan.objects.create(name="Mois", price=Decimal("1000"))
    now = timezone.now()
    Subscription.objects.create(user=user, plan=plan, starts_at=now, ends_at=now + timedelta(days=30), is_active=True)


def test_premium_correction_redirects_visitors_to_plans(client, paper):
    response = client.get(reverse("exams:correction_download", args=[paper.pk]))
    assert response["Location"] == reverse("exams:correction", args=[paper.pk])
    detail = client.get(reverse("exams:paper_detail", args=[paper.pk]))
    assert "Corrigé réservé aux abonnés".encode() in detail.content
    # Le sujet lui-même reste gratuit.
    assert client.get(reverse("exams:download", args=[paper.pk]))["Location"].endswith("papers/x.pdf")


def test_subscriber_gets_premium_correction(client, paper):
    user = User.objects.create_user(username="a", email="a@example.com", password="pass-123456")
    subscribe(user)
    client.force_login(user)
    assert client.get(reverse("exams:correction_download", args=[paper.pk]))["Location"].endswith("papers/c.pdf")


def test_expired_subscription_is_refused(client, paper):
    user = User.objects.create_user(username="b", email="b@example.com", password="pass-123456")
    plan = Plan.objects.create(name="Mois", price=Decimal("1000"))
    past = timezone.now() - timedelta(days=40)
    Subscription.objects.create(user=user, plan=plan, starts_at=past, ends_at=past + timedelta(days=30), is_active=True)
    client.force_login(user)
    assert client.get(reverse("exams:correction_download", args=[paper.pk]))["Location"] == reverse(
        "exams:correction", args=[paper.pk]
    )


def test_premium_resource_is_locked(client, paper):
    resource = StudyResource.objects.create(
        title="Manuel", subject=paper.subject, level=paper.exam.level,
        bundled_file="papers/m.pdf", is_published=True, is_premium=True,
    )
    for name in ("exams:resource_download", "exams:resource_preview"):
        assert client.get(reverse(name, args=[resource.pk]))["Location"] == reverse("payments:plans")
    assert "réservé aux abonnés".encode() in client.get(resource.get_absolute_url()).content
