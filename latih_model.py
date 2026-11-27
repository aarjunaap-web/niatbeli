"""Melatih model prediksi niat beli pengunjung toko online.

Sumber data : UCI Machine Learning Repository
              "Online Shoppers Purchasing Intention Dataset" (Sakar & Kastro)
Link        : https://archive.ics.uci.edu/dataset/468/online+shoppers+purchasing+intention+dataset
DOI         : https://doi.org/10.24432/C5F88Q
Lisensi     : CC BY 4.0 (https://creativecommons.org/licenses/by/4.0/)

Program ini ditulis sendiri untuk proyek UAS. Yang diambil dari sumber hanya datanya.
Cara menjalankan: python latih_model.py
"""
import json
from pathlib import Path

import joblib
import numpy as np
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.ensemble import RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (accuracy_score, confusion_matrix, f1_score,
                             precision_score, recall_score, roc_auc_score)
from sklearn.model_selection import (StratifiedKFold, cross_val_predict,
                                     train_test_split)
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler
from sklearn.tree import DecisionTreeClassifier

FOLDER = Path(__file__).resolve().parent
BERKAS_DATA = FOLDER / "data" / "online_shoppers_intention.csv"
FOLDER_HASIL = FOLDER / "prediksi" / "ml"
ACAK = 42  # angka acak dikunci supaya hasilnya sama setiap dijalankan

KOLOM_ANGKA = [
    "Administrative", "Administrative_Duration",
    "Informational", "Informational_Duration",
    "ProductRelated", "ProductRelated_Duration",
    "BounceRates", "ExitRates", "PageValues", "SpecialDay",
]
# Kode OperatingSystems, Browser, Region, dan TrafficType hanyalah nomor label,
# bukan besaran, jadi diperlakukan sebagai kategori.
KOLOM_KATEGORI = [
    "Month", "OperatingSystems", "Browser", "Region",
    "TrafficType", "VisitorType", "Weekend",
]
TARGET = "Revenue"


def baca_data():
    data = pd.read_csv(BERKAS_DATA)
    jumlah_awal = len(data)
    data = data.drop_duplicates().reset_index(drop=True)  # buang baris kembar
    return data, jumlah_awal


def buat_pipeline(model, kolom_angka):
    """Menggabungkan preprocessing dan model menjadi satu alur."""
    persiapan = ColumnTransformer([
        # angka disamakan skalanya
        ("angka", StandardScaler(), kolom_angka),
        # kategori diubah menjadi kolom 0/1
        ("kategori", OneHotEncoder(handle_unknown="ignore"), KOLOM_KATEGORI),
    ])
    return Pipeline([("persiapan", persiapan), ("model", model)])


def daftar_model():
    # class_weight="balanced": kelas "beli" yang sedikit diberi bobot lebih besar
    return {
        "Regresi Logistik": LogisticRegression(max_iter=3000, class_weight="balanced"),
        "Decision Tree": DecisionTreeClassifier(
            max_depth=6, min_samples_leaf=20, class_weight="balanced", random_state=ACAK),
        "Random Forest": RandomForestClassifier(
            n_estimators=200, max_depth=12, min_samples_leaf=5,
            class_weight="balanced", random_state=ACAK),
    }


def cari_ambang(pipeline, X_latih, y_latih):
    """Memilih ambang peluang dengan F1 terbaik, HANYA memakai data latih."""
    lipatan = StratifiedKFold(n_splits=5, shuffle=True, random_state=ACAK)
    # setiap baris diprediksi oleh model yang tidak pernah melihat baris itu
    peluang = cross_val_predict(
        pipeline, X_latih, y_latih, cv=lipatan, method="predict_proba")[:, 1]
    kandidat = np.round(np.arange(0.10, 0.91, 0.01), 2)
    skor = [f1_score(y_latih, peluang >= a) for a in kandidat]
    terbaik = int(np.argmax(skor))
    return float(kandidat[terbaik]), float(skor[terbaik])


def hitung_metrik(y_asli, peluang, ambang):
    tebakan = peluang >= ambang
    tn, fp, fn, tp = confusion_matrix(y_asli, tebakan).ravel()
    return {
        "akurasi": float(accuracy_score(y_asli, tebakan)),
        "precision": float(precision_score(y_asli, tebakan, zero_division=0)),
        "recall": float(recall_score(y_asli, tebakan)),
        "f1": float(f1_score(y_asli, tebakan)),
        "roc_auc": float(roc_auc_score(y_asli, peluang)),
        "tp": int(tp), "tn": int(tn), "fp": int(fp), "fn": int(fn),
    }


def latih_dan_uji(X_latih, X_uji, y_latih, y_uji, kolom_angka):
    hasil = {}
    for nama, model in daftar_model().items():
        pipeline = buat_pipeline(model, kolom_angka)
        ambang, f1_cv = cari_ambang(pipeline, X_latih, y_latih)
        pipeline.fit(X_latih, y_latih)
        peluang = pipeline.predict_proba(X_uji)[:, 1]
        hasil[nama] = {
            "pipeline": pipeline, "ambang": ambang, "f1_cv": f1_cv,
            "uji": hitung_metrik(y_uji, peluang, ambang),
        }
    return hasil


def main():
    data, jumlah_awal = baca_data()
    X = data[KOLOM_ANGKA + KOLOM_KATEGORI]
    y = data[TARGET].astype(int)

    # 70% latih, 30% uji; stratify menjaga persentase "beli" tetap sama
    X_latih, X_uji, y_latih, y_uji = train_test_split(
        X, y, test_size=0.30, stratify=y, random_state=ACAK)

    hasil = latih_dan_uji(X_latih, X_uji, y_latih, y_uji, KOLOM_ANGKA)
    # model dipilih dari skor validasi silang data latih, bukan dari data uji
    nama_terbaik = max(hasil, key=lambda n: hasil[n]["f1_cv"])
    terbaik = hasil[nama_terbaik]

    # pembanding sederhana: selalu menebak "tidak membeli"
    pembanding = hitung_metrik(y_uji, np.zeros(len(y_uji)), 0.5)

    # dua contoh nyata dari data uji untuk tombol "isi contoh" di website
    peluang_uji = terbaik["pipeline"].predict_proba(X_uji)[:, 1]
    contoh = {}
    for kunci, label in (("beli", 1), ("tidak", 0)):
        tebakan_benar = (y_uji.to_numpy() == label) & ((peluang_uji >= terbaik["ambang"]) == label)
        posisi = np.flatnonzero(tebakan_benar)[0]
        contoh[kunci] = json.loads(X_uji.iloc[[posisi]].to_json(orient="records"))[0]

    # percobaan tambahan: bagaimana jika kolom PageValues tidak dipakai?
    angka_tanpa = [k for k in KOLOM_ANGKA if k != "PageValues"]
    tanpa = latih_dan_uji(X_latih, X_uji, y_latih, y_uji, angka_tanpa)
    tanpa_terbaik = max(tanpa, key=lambda n: tanpa[n]["f1_cv"])

    ringkasan = {
        "jumlah_awal": jumlah_awal,
        "jumlah_bersih": len(data),
        "duplikat": jumlah_awal - len(data),
        "persen_beli": float(y.mean() * 100),
        "jumlah_latih": len(X_latih),
        "jumlah_uji": len(X_uji),
        "model_dipakai": nama_terbaik,
        "ambang": terbaik["ambang"],
        "perbandingan": [
            {"nama": n, "ambang": h["ambang"], "f1_cv": h["f1_cv"], **h["uji"]}
            for n, h in hasil.items()
        ],
        "pembanding": pembanding,
        "tanpa_pagevalues": {
            "nama": tanpa_terbaik, "ambang": tanpa[tanpa_terbaik]["ambang"],
            **tanpa[tanpa_terbaik]["uji"],
        },
    }

    FOLDER_HASIL.mkdir(parents=True, exist_ok=True)
    # yang disimpan adalah model yang diuji (dilatih dengan 70% data)
    joblib.dump(terbaik["pipeline"], FOLDER_HASIL / "model_niat_beli.joblib", compress=3)
    (FOLDER_HASIL / "ringkasan.json").write_text(
        json.dumps(ringkasan, indent=2), encoding="utf-8")
    (FOLDER_HASIL / "contoh.json").write_text(
        json.dumps(contoh, indent=2), encoding="utf-8")
    print(json.dumps(ringkasan, indent=2))


if __name__ == "__main__":
    main()
