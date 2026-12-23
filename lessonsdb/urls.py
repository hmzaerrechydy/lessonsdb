from django.urls import path
from . import views

app_name = "lessonsdb"

urlpatterns = [
    path("", views.lesson_list, name="lesson_list"),
    path("<slug:slug>/", views.lesson_detail, name="lesson_detail"),
    path("<slug:slug>/<path:filename>", views.lesson_asset, name="lesson_asset"),
]
