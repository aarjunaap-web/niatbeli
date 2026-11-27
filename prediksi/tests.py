from django.test import SimpleTestCase
from django.urls import reverse

from .forms import SesiForm
from .layanan import muat_json, prediksi


class UjiAplikasi(SimpleTestCase):
    def test_semua_halaman_terbuka(self):
        for nama in ("beranda", "evaluasi", "tentang"):
            self.assertEqual(self.client.get(reverse(nama)).status_code, 200)

    def test_contoh_ditebak_sesuai(self):
        contoh = muat_json("contoh.json")
        self.assertTrue(prediksi(contoh["beli"])["akan_beli"])
        self.assertFalse(prediksi(contoh["tidak"])["akan_beli"])

    def test_kirim_formulir(self):
        isian = dict(muat_json("contoh.json")["beli"])
        if not isian["Weekend"]:
            del isian["Weekend"]  # kotak yang tidak dicentang memang tidak dikirim
        balasan = self.client.post(reverse("beranda"), isian)
        self.assertContains(balasan, "Diperkirakan MEMBELI")

    def test_durasi_tanpa_halaman_ditolak(self):
        isian = dict(muat_json("contoh.json")["tidak"])
        isian.update(Informational=0, Informational_Duration=50)
        form = SesiForm(isian)
        self.assertFalse(form.is_valid())
        self.assertIn("Informational_Duration", form.errors)
