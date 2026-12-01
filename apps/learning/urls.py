from django.urls import path

from . import views

app_name = "learning"
urlpatterns = [
    path("mes-formations/", views.my_courses, name="my_courses"),
    path("certificats/<int:pk>/", views.certificate_detail, name="certificate"),
    path("certificats/<int:pk>/telecharger/", views.certificate_download, name="certificate_download"),
]
