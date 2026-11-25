from django.urls import path

from . import views

app_name = "exams"
urlpatterns = [
    path("", views.exam_list, name="list"),
    path("sujets/", views.paper_list, name="papers"),
    path("sujets/<int:pk>/", views.paper_detail, name="paper_detail"),
    path("sujets/<int:pk>/telecharger/", views.paper_download, name="download"),
]
