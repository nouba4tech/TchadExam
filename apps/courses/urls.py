from django.urls import path

from . import views

app_name = "courses"
urlpatterns = [
    path("", views.course_list, name="list"),
    path("lecons/<int:pk>/telecharger/", views.lesson_resource_download, name="lesson_download"),
    path("<slug:slug>/", views.course_detail, name="detail"),
]
