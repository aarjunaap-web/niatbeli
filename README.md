# NiatBeli: Prediksi Niat Beli Pengunjung Toko Online

Aplikasi web *machine learning* untuk memperkirakan apakah sesi kunjungan pengunjung toko online akan berakhir dengan pembelian. Dibuat sebagai proyek akhir individu mata kuliah Sistem Cerdas, D3 Teknologi Informasi, Politeknik Negeri Madiun.

- **Demo Live:** https://niatbeli.vercel.app/
- **Pembuat:** Arjuna Anggara Putra

## Masalah yang diselesaikan
Hanya sebagian kecil pengunjung toko online yang membeli. NiatBeli memperkirakan apakah satu sesi kunjungan akan berakhir dengan pembelian.

## Dataset
- Sumber: UCI Machine Learning Repository, *Online Shoppers Purchasing Intention* (C. Sakar, Y. Kastro): https://archive.ics.uci.edu/dataset/468/online+shoppers+purchasing+intention+dataset
- DOI: https://doi.org/10.24432/C5F88Q
- Lisensi: CC BY 4.0, https://creativecommons.org/licenses/by/4.0/
- Jumlah data: 12.330 sesi, 17 fitur, 1 target (`Revenue`). Setelah 125 baris kembar dibuang: 12.205 sesi, 15,6% membeli.
- Hanya datanya yang diambil dari sumber. Program dibuat untuk proyek ini.

## Metode
Klasifikasi *machine learning* dengan scikit-learn.
- Preprocessing: buang baris kembar, `StandardScaler` untuk 10 kolom angka, `OneHotEncoder` untuk 7 kolom kategori.
- Pembagian data: 70% latih (8.543), 30% uji (3.662), *stratified*, `random_state=42`.
- Ketidakseimbangan kelas: `class_weight="balanced"`.
- Ambang keputusan tiap model dipilih dari validasi silang 5 lipatan pada data latih.
- Model yang dipakai dipilih dari F1 validasi silang tertinggi: **Random Forest** (ambang 0,60).

## Hasil & evaluasi (data uji)
| Model | F1 validasi silang | Akurasi | Precision | Recall | F1 uji | ROC AUC |
|---|---|---|---|---|---|---|
| Regresi Logistik | 0,638 | 88,3% | 61,9% | 64,7% | 63,2% | 0,898 |
| Decision Tree | 0,672 | 89,2% | 64,3% | 68,9% | 66,5% | 0,919 |
| **Random Forest** | **0,677** | 88,3% | 60,1% | 74,1% | 66,4% | 0,924 |
| Selalu menebak "tidak membeli" | - | 84,4% | 0% | 0% | 0% | 0,500 |

Confusion matrix Random Forest: TP 424, TN 2.809, FP 281, FN 148.

Percobaan tanpa `PageValues` (Random Forest): F1 41,3%, precision 31,3%, recall 60,7%, ROC AUC 0,774.

## Refleksi singkat
- **Berhasil:** Random Forest menemukan 74,1% pembeli di data uji. F1-nya 66,4%, sedangkan tebakan "tidak membeli" terus-menerus mendapat 0%.
- **Wawasan:** akurasi saja menipu karena datanya tidak seimbang.
- **Kurang berhasil:** precision 60,1%, jadi sekitar 4 dari 10 tebakan "membeli" ternyata salah. Selisih dengan Decision Tree sangat kecil; F1 uji Decision Tree bahkan 0,1 poin lebih tinggi. Random Forest tetap dipakai karena pilihan ditentukan oleh validasi silang, bukan data uji.
- **Keterbatasan:** model sangat bergantung pada `PageValues`, yang dihitung dengan memperhitungkan transaksi dan belum tentu tersedia saat sesi berlangsung. Data hanya dari satu toko, tanpa bulan Januari dan April.
- **Rencana perbaikan:** mencari fitur perilaku yang tersedia saat kunjungan berlangsung, mencoba model lain, dan menguji dengan data toko lain.

## Struktur proyek
```
latih_model.py        melatih dan mengevaluasi model
data/                 dataset CSV
config/               pengaturan Django
prediksi/forms.py     formulir dan validasi
prediksi/layanan.py   memuat model dan menghitung prediksi
prediksi/views.py     logika halaman
prediksi/templates/   tampilan HTML
prediksi/static/      CSS
prediksi/ml/          model, ringkasan metrik, contoh data
prediksi/tests.py     pengujian
```

## Cara menjalankan aplikasi

Pastikan Python 3.12 atau lebih baru sudah terpasang. Dari folder proyek, jalankan perintah berikut di PowerShell:

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -e .
python manage.py runserver
```

Buka `http://127.0.0.1:8000/` di browser. Halaman **Beranda** menjelaskan alur proyek; pilih **Prediksi** untuk mencoba data contoh atau mengisi data sesi, **Data** untuk melihat sumber dan variabel, serta **Evaluasi** untuk membaca hasil pengujian model.

## Cara membaca demo

1. Dari Beranda, pilih **Mulai prediksi**.
2. Di halaman Prediksi, pilih salah satu sesi contoh. Contoh akan mengisi kolom; tekan **Lihat hasil prediksi** untuk menjalankan model.
3. Baca hasil sebagai keluaran model, bukan kepastian pembelian. Skor kelas membeli bukan probabilitas yang terkalibrasi.
4. Gunakan halaman Data, Evaluasi, dan Tentang untuk melihat sumber, metode, metrik, serta keterbatasannya.

Formulir lengkap memakai variabel analitik dari dataset, sehingga bukan formulir survei untuk pengunjung umum. Nilai kode browser, wilayah, sistem operasi, dan sumber trafik hanya mengikuti kode dataset.
