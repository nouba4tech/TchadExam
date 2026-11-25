from django.urls import path

from . import views

app_name = "community"
urlpatterns = [path("favoris/", views.favorites, name="favorites")]
