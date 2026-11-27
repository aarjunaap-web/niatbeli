"""Formulir input satu sesi kunjungan beserta pemeriksaannya."""
from django import forms

BULAN = [("Feb", "Februari"), ("Mar", "Maret"), ("May", "Mei"), ("June", "Juni"),
         ("Jul", "Juli"), ("Aug", "Agustus"), ("Sep", "September"),
         ("Oct", "Oktober"), ("Nov", "November"), ("Dec", "Desember")]
PENGUNJUNG = [("Returning_Visitor", "Pengunjung lama"),
              ("New_Visitor", "Pengunjung baru"), ("Other", "Lainnya")]


def jumlah(label, bantuan="Jumlah halaman dalam satu sesi kunjungan."):
    return forms.IntegerField(label=label, min_value=0, max_value=1000, initial=0, help_text=bantuan)


def angka(label, maksimum, bantuan=""):
    return forms.FloatField(
        label=label, min_value=0, max_value=maksimum, initial=0, help_text=bantuan,
        widget=forms.NumberInput(attrs={"step": "any", "min": 0, "max": maksimum}))


def kode(label, terakhir):
    # dataset hanya memberi nomor kode, tanpa nama aslinya
    pilihan = [(i, f"Kode {i}") for i in range(1, terakhir + 1)]
    return forms.TypedChoiceField(label=label, choices=pilihan, coerce=int, initial=1)


class SesiForm(forms.Form):
    Administrative = jumlah("Halaman administrasi")
    Administrative_Duration = angka("Waktu di halaman administrasi (detik)", 100000, "Total waktu pada halaman akun atau administrasi.")
    Informational = jumlah("Halaman informasi")
    Informational_Duration = angka("Waktu di halaman informasi (detik)", 100000, "Total waktu pada halaman informasi.")
    ProductRelated = jumlah("Halaman produk")
    ProductRelated_Duration = angka("Waktu di halaman produk (detik)", 100000, "Total waktu pada halaman produk.")
    BounceRates = angka("Bounce rate", 1, "Masukkan desimal dari 0 sampai 1. Contoh: 0.02 berarti 2%.")
    ExitRates = angka("Exit rate", 1, "Masukkan desimal dari 0 sampai 1. Contoh: 0.04 berarti 4%.")
    PageValues = angka("Page value", 1000, "Nilai dari Google Analytics. Fitur ini dapat memakai informasi transaksi, jadi belum tentu tersedia saat sesi berlangsung.")
    SpecialDay = angka("Kedekatan dengan hari khusus", 1, "0 berarti tidak dekat; 1 berarti tepat pada hari khusus.")
    Month = forms.ChoiceField(label="Bulan", choices=BULAN, initial="Nov")
    VisitorType = forms.ChoiceField(label="Jenis pengunjung", choices=PENGUNJUNG)
    Weekend = forms.BooleanField(label="Kunjungan terjadi pada akhir pekan", required=False)
    OperatingSystems = kode("Kode sistem operasi", 8)
    Browser = kode("Kode browser", 13)
    Region = kode("Kode wilayah", 9)
    TrafficType = kode("Kode sumber kunjungan", 20)

    def clean(self):
        """Lama kunjungan tidak mungkin ada jika tidak ada halaman yang dibuka."""
        isian = super().clean()
        for jenis in ("Administrative", "Informational", "ProductRelated"):
            nama_lama = f"{jenis}_Duration"
            if isian.get(jenis) == 0 and (isian.get(nama_lama) or 0) > 0:
                self.add_error(nama_lama, "Harus 0 karena jumlah halamannya 0.")
        return isian
