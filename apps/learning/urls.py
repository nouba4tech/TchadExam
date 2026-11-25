from django.urls import path

from . import views

app_name = "learning"
urlpatterns = [path("mes-formations/", views.my_courses, name="my_courses")]
