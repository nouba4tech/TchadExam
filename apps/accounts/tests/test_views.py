import pytest
from django.urls import reverse

from apps.accounts.forms import RegistrationForm


@pytest.mark.django_db
def test_registration_creates_account_and_profile(client):
    response = client.post(
        reverse("accounts:register"),
        {
            "first_name": "Amina",
            "last_name": "Mahamat",
            "username": "amina",
            "email": "amina@example.com",
            "password1": "Strong-test-password-2026!",
        },
    )

    assert response.status_code == 302
    from apps.accounts.models import User

    user = User.objects.get(username="amina")
    assert user.profile.user_id == user.id
    assert "_auth_user_id" in client.session


def test_registration_form_has_single_password_field():
    form = RegistrationForm()

    assert form.fields["username"].help_text == ""
    assert "password2" not in form.fields
    assert form.fields["password1"].widget.attrs["autocomplete"] == "new-password"


@pytest.mark.django_db
def test_registration_rejects_weak_password(client):
    response = client.post(
        reverse("accounts:register"),
        {"first_name": "A", "last_name": "B", "username": "ab", "email": "ab@example.com", "password1": "1234"},
    )
    assert response.status_code == 200
    from apps.accounts.models import User

    assert not User.objects.filter(username="ab").exists()


@pytest.mark.django_db
def test_register_page_offers_password_generator(client):
    content = client.get(reverse("accounts:register")).content.decode()
    assert "data-generate-password" in content and "data-toggle-password" in content


@pytest.mark.django_db
def test_profile_requires_login(client):
    response = client.get(reverse("accounts:profile"))
    assert response.status_code == 302
    assert reverse("accounts:login") in response.url
