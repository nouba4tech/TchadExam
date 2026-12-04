from django.urls import path

from . import views

app_name = "exams"
urlpatterns = [
    path("", views.exam_list, name="list"),
    path("sujets/", views.paper_list, name="papers"),
    path("sujets/<int:pk>/", views.paper_detail, name="paper_detail"),
    path("sujets/<int:pk>/apercu/", views.paper_preview, name="preview"),
    path("sujets/<int:pk>/telecharger/", views.paper_download, name="download"),
    path("sujets/<int:pk>/corrige/", views.correction, name="correction"),
    path("sujets/<int:pk>/corrige/telecharger/", views.paper_correction_download, name="correction_download"),
    path("ressources/", views.resource_list, name="resources"),
    path("ressources/<int:pk>/couverture.svg", views.resource_cover, name="resource_cover"),
    path("ressources/<int:pk>/", views.resource_detail, name="resource_detail"),
    path("ressources/<int:pk>/apercu/", views.resource_preview, name="resource_preview"),
    path("ressources/<int:pk>/telecharger/", views.resource_download, name="resource_download"),
]
