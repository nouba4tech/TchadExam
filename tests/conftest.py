import pytest
from django.contrib.auth import get_user_model


@pytest.fixture
def user(db):
    return get_user_model().objects.create_user(
        username="test-student",
        email="student@example.com",
        password="test-password-2026",
    )
