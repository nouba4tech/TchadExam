import pytest
from django.urls import reverse


@pytest.mark.django_db
@pytest.mark.parametrize("name", ["core:legal", "core:terms", "core:privacy"])
def test_legal_pages_render(client, name):
    response = client.get(reverse(name))
    assert response.status_code == 200
    assert reverse("core:privacy").encode() in response.content


@pytest.mark.django_db
def test_robots_points_to_sitemap(client):
    response = client.get("/robots.txt")
    assert response.status_code == 200
    assert b"Disallow: /admin/" in response.content
    assert b"/sitemap.xml" in response.content


@pytest.mark.django_db
def test_sitemap_lists_published_papers(client):
    from django.core.management import call_command

    call_command("import_banque_sujets")
    response = client.get("/sitemap.xml")
    assert response.status_code == 200
    assert b"/examens/sujets/" in response.content
    assert b"/mentions-legales/" in response.content
