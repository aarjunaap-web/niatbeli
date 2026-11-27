"""Mengatur apa yang ditampilkan di setiap halaman."""
from django.shortcuts import render

from .forms import SesiForm
from .layanan import muat_json, prediksi


def beranda(request):
    hasil = None
    if request.method == "POST":  # tombol "Prediksi" ditekan
        form = SesiForm(request.POST)
        if form.is_valid():
            hasil = prediksi(form.cleaned_data)
    else:
        # ?contoh=beli atau ?contoh=tidak mengisi formulir dengan data nyata
        contoh = muat_json("contoh.json").get(request.GET.get("contoh"))
        form = SesiForm(initial=contoh)
    return render(request, "prediksi/beranda.html", {"form": form, "hasil": hasil})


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
    return render(request, "prediksi/tentang.html", {"r": muat_json("ringkasan.json")})
