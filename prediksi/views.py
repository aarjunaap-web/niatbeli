"""Mengatur apa yang ditampilkan di setiap halaman."""
from django.shortcuts import render

from .forms import SesiForm
from .layanan import muat_json, prediksi


def beranda(request):
    """Halaman pengantar agar pengunjung tahu tujuan aplikasi sebelum mencoba."""
    r = muat_json("ringkasan.json")
    return render(request, "prediksi/beranda.html", {"r": r})


def halaman_prediksi(request):
    hasil = None
    if request.method == "POST":  # tombol "Prediksi" ditekan
        form = SesiForm(request.POST)
        if form.is_valid():
            hasil = prediksi(form.cleaned_data)
    else:
        # ?contoh=beli atau ?contoh=tidak mengisi formulir dengan data nyata
        contoh = muat_json("contoh.json").get(request.GET.get("contoh"))
        form = SesiForm(initial=contoh)
        if contoh:
            hasil = prediksi(contoh)
    return render(request, "prediksi/prediksi.html", {"form": form, "hasil": hasil})


def persen(metrik):
    """Mengubah metrik 0-1 menjadi 0-100 untuk ditampilkan."""
    kunci = ("akurasi", "precision", "recall", "f1")
    return {**metrik, **{k: metrik[k] * 100 for k in kunci}}


def evaluasi(request):
    r = muat_json("ringkasan.json")
    daftar = [persen(m) for m in r["perbandingan"]]
    dipakai = next(m for m in daftar if m["nama"] == r["model_dipakai"])
    return render(request, "prediksi/evaluasi.html", {
        "r": r,
        "daftar": daftar,
        "dipakai": dipakai,
        "pembanding": persen(r["pembanding"]),
        "tanpa": persen(r["tanpa_pagevalues"]),
    })


def tentang(request):
    r = muat_json("ringkasan.json")
    dipakai = next(m for m in r["perbandingan"] if m["nama"] == r["model_dipakai"])
    return render(request, "prediksi/tentang.html", {
        "r": r,
        "precision": dipakai["precision"] * 100,
    })


def data(request):
    return render(request, "prediksi/data.html", {"r": muat_json("ringkasan.json")})
