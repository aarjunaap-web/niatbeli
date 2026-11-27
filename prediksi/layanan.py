"""Memuat model tersimpan dan menghitung prediksi."""
import json
from functools import lru_cache
from pathlib import Path

import joblib
import pandas as pd

FOLDER_ML = Path(__file__).resolve().parent / "ml"


@lru_cache(maxsize=1)  # model cukup dibaca sekali, lalu disimpan di memori
def muat_model():
    return joblib.load(FOLDER_ML / "model_niat_beli.joblib")


@lru_cache(maxsize=None)
def muat_json(nama_berkas):
    return json.loads((FOLDER_ML / nama_berkas).read_text(encoding="utf-8"))


def prediksi(isian):
    """isian: dictionary berisi 17 fitur. Hasil: peluang dan keputusan."""
    model = muat_model()
    # urutan kolom disamakan dengan urutan saat model dilatih
    baris = pd.DataFrame([isian])[list(model.feature_names_in_)]
    peluang = float(model.predict_proba(baris)[0, 1])  # kolom 1 = kelas "beli"
    ambang = muat_json("ringkasan.json")["ambang"]
    return {
        "peluang": peluang * 100,
        "ambang": ambang * 100,
        "akan_beli": peluang >= ambang,
    }
