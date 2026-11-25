import pytest
from django.urls import reverse


@pytest.mark.django_db
def test_homepage_renders_empty_catalog(client):
    response = client.get(reverse("home"))
    assert response.status_code == 200
    assert b"Chaque r" in response.content
    assert b"Annales" in response.content
