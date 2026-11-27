from django.urls import path

from . import views

urlpatterns = [
    path("", views.beranda, name="beranda"),
    path("evaluasi/", views.evaluasi, name="evaluasi"),
    path("tentang/", views.tentang, name="tentang"),
]
