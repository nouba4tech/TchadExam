import pytest
from django.urls import reverse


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
            "password2": "Strong-test-password-2026!",
        },
    )

    assert response.status_code == 302
    from apps.accounts.models import User

    user = User.objects.get(username="amina")
    assert user.profile.user_id == user.id
    assert "_auth_user_id" in client.session


@pytest.mark.django_db
def test_profile_requires_login(client):
    response = client.get(reverse("accounts:profile"))
    assert response.status_code == 302
    assert reverse("accounts:login") in response.url
