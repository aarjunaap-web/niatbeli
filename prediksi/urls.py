from django.urls import path

from . import views

urlpatterns = [
    path("", views.beranda, name="beranda"),
    path("prediksi/", views.halaman_prediksi, name="prediksi"),
    path("data/", views.data, name="data"),
    path("evaluasi/", views.evaluasi, name="evaluasi"),
    path("tentang/", views.tentang, name="tentang"),
]
