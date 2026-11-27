# Panduan video (5-10 menit)

| Menit | Isi |
|---|---|
| 0:00-1:00 | Nama, NIM, masalah, dataset, lisensi CC BY 4.0, teknik (ML klasifikasi) |
| 1:00-3:00 | Demo: contoh membeli, contoh tidak membeli, ubah PageValues lalu prediksi lagi, tunjukkan pesan validasi |
| 3:00-4:00 | Halaman Evaluasi |
| 4:00-9:00 | Kode: latih_model.py, layanan.py, forms.py, views.py, urls.py |
| 9:00-10:00 | Refleksi dan keterbatasan |

## Inti penjelasan kode
**latih_model.py**
1. `baca_data`: membaca CSV dan membuang baris kembar.
2. `buat_pipeline`: preprocessing dan model dijadikan satu, sehingga skala hanya dipelajari dari data latih dan website memakai langkah yang sama.
3. `train_test_split`: 70:30. `stratify=y` menjaga persentase pembeli sama di kedua bagian.
4. `cari_ambang`: mencoba ambang 0,10 sampai 0,90 pada validasi silang data latih, lalu mengambil F1 tertinggi.
5. `hitung_metrik`: confusion matrix, akurasi, precision, recall, F1, ROC AUC.
6. `main`: membandingkan model, memilih yang terbaik, mencoba tanpa PageValues, menyimpan hasil.

**Website**
- `urls.py`: menghubungkan alamat dengan fungsi di `views.py`.
- `forms.py`: 17 input dan pemeriksaannya.
- `views.beranda`: jika POST, formulir diperiksa lalu dikirim ke `prediksi`; jika tidak, formulir ditampilkan.
- `layanan.py`: memuat model sekali (`lru_cache`), menyusun satu baris data, menghitung skor, membandingkan dengan ambang.

## Latihan tanya jawab
- **Kenapa tidak cukup akurasi?** Hanya 15,6% yang membeli. Menebak "tidak" terus sudah 84,4%.
- **Precision dan recall?** Precision: dari yang ditebak beli, berapa yang benar. Recall: dari pembeli asli, berapa yang ditemukan.
- **F1?** Rata-rata harmonik precision dan recall.
- **FP dan FN?** FP: ditebak beli padahal tidak. FN: ditebak tidak padahal beli.
- **Apa itu Random Forest?** Banyak pohon keputusan (di sini 200) dari sampel data yang diacak; skornya dirata-rata.
- **Fungsi class_weight?** Memberi bobot lebih besar pada kelas yang sedikit.
- **Kenapa ambang 0,60, bukan 0,50?** F1 validasi silang pada data latih paling tinggi di 0,60.
- **Kenapa random_state=42?** Supaya hasil bisa diulang. Angka 42 sendiri tidak istimewa.
- **Apa kelemahan utamanya?** Ketergantungan pada PageValues.
