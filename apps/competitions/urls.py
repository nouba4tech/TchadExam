from django.urls import path

from . import views

app_name = "competitions"
urlpatterns = [
    path("", views.competition_list, name="list"),
    path("sujets/<int:pk>/apercu/", views.paper_preview, name="paper_preview"),
    path("sujets/<int:pk>/telecharger/", views.paper_download, name="paper_download"),
    path("sujets/<int:pk>/corrige/apercu/", views.correction_preview, name="correction_preview"),
    path("sujets/<int:pk>/corrige/telecharger/", views.correction_download, name="correction_download"),
    path("<int:pk>/", views.competition_detail, name="detail"),
]
