"""Logika inti SoilMatch: data, model, dan penjelasan hasil (tanpa kode UI)."""
from __future__ import annotations

import csv
import datetime as dt
import json
import logging
import os
import urllib.request

import numpy as np
import pandas as pd
import streamlit as st

BASE = os.path.dirname(os.path.abspath(__file__))


def path(*parts: str) -> str:
    return os.path.join(BASE, *parts)


# Rentang slider mengikuti rentang data latih (bukan 0-100 seperti versi lama).
PARAMS = [
    dict(key="N", label="Nitrogen (N)", unit="", lo=0.0, hi=140.0, step=1.0, default=90.0, tab=0,
         tool="Uji tanah (PUTK / test kit) atau laboratorium tanah",
         help="Rasio kandungan nitrogen tanah. Daun menguning sering jadi tanda nitrogen rendah."),
    dict(key="P", label="Fosfor (P)", unit="", lo=5.0, hi=145.0, step=1.0, default=42.0, tab=0,
         tool="Uji tanah (PUTK / test kit) atau laboratorium tanah",
         help="Rasio kandungan fosfor tanah. Penting untuk akar dan pembungaan."),
    dict(key="K", label="Kalium (K)", unit="", lo=5.0, hi=205.0, step=1.0, default=43.0, tab=0,
         tool="Uji tanah (PUTK / test kit) atau laboratorium tanah",
         help="Rasio kandungan kalium tanah. Penting untuk kualitas buah dan ketahanan tanaman."),
    dict(key="temperature", label="Suhu udara", unit="°C", lo=8.0, hi=44.0, step=0.1, default=20.9, tab=1,
         tool="Termometer udara atau data BMKG setempat", help="Rata-rata suhu udara di lahan."),
    dict(key="humidity", label="Kelembapan udara", unit="%", lo=14.0, hi=100.0, step=0.1, default=82.0, tab=1,
         tool="Higrometer atau data BMKG setempat", help="Rata-rata kelembapan relatif udara."),
    dict(key="ph", label="Keasaman tanah (pH)", unit="", lo=3.5, hi=10.0, step=0.1, default=6.5, tab=1,
         tool="pH meter tanah atau kertas lakmus / test kit pH",
         help="pH 7 netral; di bawah 7 asam, di atas 7 basa."),
    dict(key="rainfall", label="Curah hujan", unit="mm", lo=20.0, hi=300.0, step=1.0, default=203.0, tab=1,
         tool="Penakar hujan atau data BMKG setempat", help="Curah hujan di lokasi lahan."),
]
FEATURES = [p["key"] for p in PARAMS]
PARAMS_DEFAULTS = [p["default"] for p in PARAMS]

TIPS = {  # (fitur, arah) -> saran umum; selalu disertai anjuran konsultasi penyuluh
    ("N", "Rendah"): "Nitrogen rendah: tambahkan kompos/pupuk kandang atau pupuk N (mis. urea) secara bertahap.",
    ("N", "Tinggi"): "Nitrogen tinggi: kurangi pupuk N agar tanaman tidak terlalu rimbun dan rentan penyakit.",
    ("P", "Rendah"): "Fosfor rendah: pertimbangkan pupuk P (mis. SP-36) atau pupuk organik kaya fosfor.",
    ("P", "Tinggi"): "Fosfor tinggi: tunda pemberian pupuk P pada musim tanam ini.",
    ("K", "Rendah"): "Kalium rendah: pertimbangkan pupuk K (mis. KCl) atau abu sekam/kompos.",
    ("K", "Tinggi"): "Kalium tinggi: tidak perlu tambahan pupuk K untuk sementara.",
    ("ph", "Rendah"): "Tanah terlalu asam: pengapuran (kapur dolomit) dan bahan organik dapat menaikkan pH.",
    ("ph", "Tinggi"): "Tanah terlalu basa: bahan organik atau belerang dapat membantu menurunkan pH.",
    ("temperature", "Rendah"): "Suhu lebih rendah dari kebutuhan ideal: pertimbangkan musim tanam yang lebih hangat.",
    ("temperature", "Tinggi"): "Suhu lebih tinggi dari kebutuhan ideal: pertimbangkan naungan atau waktu tanam lebih sejuk.",
    ("humidity", "Rendah"): "Udara lebih kering dari ideal: perhatikan jadwal penyiraman dan mulsa.",
    ("humidity", "Tinggi"): "Udara lebih lembap dari ideal: waspadai jamur, jaga jarak tanam dan drainase.",
    ("rainfall", "Rendah"): "Hujan lebih sedikit dari ideal: siapkan irigasi tambahan.",
    ("rainfall", "Tinggi"): "Hujan lebih banyak dari ideal: perbaiki drainase agar tidak tergenang.",
}


@st.cache_data
def crops() -> dict:
    with open(path("data", "crops.json"), encoding="utf-8") as f:
        return json.load(f)


@st.cache_data
def dataset() -> pd.DataFrame:
    return pd.read_csv(path("data", "Crop_recommendation.csv"))


@st.cache_data
def stats() -> dict:
    d = dataset()
    g = d.groupby("label")[FEATURES]
    return dict(lo=g.quantile(0.1), hi=g.quantile(0.9), med=g.median(),
                gmin=d[FEATURES].min(), gmax=d[FEATURES].max())


def _fit_gnb() -> dict:
    d = dataset()
    keys = crops()["keys"]
    g = d.groupby("label")[FEATURES]
    return dict(mean=g.mean().loc[keys].values, var=g.var().loc[keys].values + 1e-6,
                logp=np.log(d.label.value_counts(normalize=True).loc[keys].values))


def _gnb_proba(m: dict, x: np.ndarray) -> np.ndarray:
    ll = -0.5 * (np.log(2 * np.pi * m["var"]) + (x - m["mean"]) ** 2 / m["var"]).sum(axis=1) + m["logp"]
    e = np.exp(ll - ll.max())
    return e / e.sum()


@st.cache_resource(show_spinner="Memuat model…")
def load_model():
    """Model dimuat SEKALI (di versi lama dimuat ulang setiap slider digeser)."""
    # TF 2.15 membawa Keras 2 sendiri. Flag TF_USE_LEGACY_KERAS hanya aman bila paket tf_keras ada
    # (TF >= 2.16); bila dipaksa tanpa paket itu, TensorFlow gagal diimpor dan LSTM tak pernah dipakai.
    try:
        import importlib.util

        if importlib.util.find_spec("tf_keras") is not None:
            os.environ.setdefault("TF_USE_LEGACY_KERAS", "1")
        import tensorflow as tf

        m = tf.keras.models.load_model(path("models", "lstm.h5"), compile=False)
        m(np.zeros((1, 7, 1), dtype="float32"), training=False)
        return "LSTM", m
    except Exception as e:  # TensorFlow tidak tersedia/gagal -> mode cadangan, aplikasi tetap hidup
        logging.getLogger("soilmatch").warning("LSTM tidak dimuat, memakai Naive Bayes: %r", e)
        return "Naive Bayes (cadangan)", _fit_gnb()


@st.cache_data(show_spinner=False, max_entries=512)
def predict(values: tuple) -> tuple[np.ndarray, str]:
    engine, m = load_model()
    x = np.asarray(values, dtype="float32")  # input mentah: model dilatih tanpa scaling
    if engine == "LSTM":
        p = np.asarray(m(x.reshape(1, 7, 1), training=False))[0].astype("float64")
    else:
        p = _gnb_proba(m, x.astype("float64"))
    return p / p.sum(), engine


def explain(idx: int, values) -> pd.DataFrame:
    """Bandingkan nilai pengguna dengan rentang ideal (persentil 10-90 data) tanaman ke-idx."""
    key, s = crops()["keys"][idx], stats()
    rows = []
    for p, v in zip(PARAMS, values):
        lo, hi = float(s["lo"].loc[key, p["key"]]), float(s["hi"].loc[key, p["key"]])
        status = "Rendah" if v < lo else "Tinggi" if v > hi else "Ideal"
        rows.append(dict(key=p["key"], Parameter=p["label"], Nilai=f"{v:g} {p['unit']}".strip(),
                         Ideal=f"{lo:.1f} – {hi:.1f}", Status=status))
    return pd.DataFrame(rows)


def fit_score(idx: int, values) -> float:
    return float((explain(idx, values).Status == "Ideal").mean())


def tips_for(df: pd.DataFrame) -> list[str]:
    return [TIPS[(r.key, r.Status)] for r in df.itertuples() if r.Status != "Ideal"]


def out_of_range(values) -> list[str]:
    s = stats()
    return [p["label"] for p, v in zip(PARAMS, values)
            if v < s["gmin"][p["key"]] or v > s["gmax"][p["key"]]]


def preset_values(key: str) -> list[float]:
    med = stats()["med"].loc[key]
    out = []
    for p in PARAMS:
        v = float(med[p["key"]])
        out.append(float(np.clip(round(v, 1 if p["step"] < 1 else 0), p["lo"], p["hi"])))
    return out


def report_pdf(name: str, conf: float, ringkas: str, df: pd.DataFrame, tips: list[str]) -> bytes | None:
    try:
        from fpdf import FPDF
    except Exception:
        return None
    clean = lambda t: t.replace("–", "-").replace("—", "-").encode("latin-1", "replace").decode("latin-1")
    pdf = FPDF()
    pdf.add_page()
    mc = lambda h, t: pdf.multi_cell(0, h, t, new_x="LMARGIN", new_y="NEXT")
    pdf.set_font("Helvetica", "B", 18)
    pdf.cell(0, 10, "Soilmatch - Laporan Rekomendasi Tanaman", new_x="LMARGIN", new_y="NEXT")
    pdf.set_font("Helvetica", "", 12)
    pdf.ln(2)
    mc(7, clean(f"Rekomendasi utama: {name} (tingkat keyakinan model {conf:.0f}%)"))
    mc(7, clean(f"{name}: {ringkas}"))
    pdf.ln(3)
    pdf.set_font("Helvetica", "B", 12)
    pdf.cell(0, 8, "Kecocokan parameter lahan", new_x="LMARGIN", new_y="NEXT")
    pdf.set_font("Helvetica", "", 11)
    for r in df.itertuples():
        mc(6, clean(f"- {r.Parameter}: {r.Nilai} (ideal {r.Ideal}) -> {r.Status}"))
    if tips:
        pdf.ln(3)
        pdf.set_font("Helvetica", "B", 12)
        pdf.cell(0, 8, "Saran umum", new_x="LMARGIN", new_y="NEXT")
        pdf.set_font("Helvetica", "", 11)
        for t in tips:
            mc(6, clean(f"- {t}"))
    pdf.ln(4)
    pdf.set_font("Helvetica", "I", 9)
    mc(5, "Rekomendasi bersifat pendukung keputusan. Konsultasikan dengan penyuluh pertanian setempat.")
    return bytes(pdf.output())


def feedback_hook() -> str:
    """URL webhook Google Apps Script dari secrets atau env; kosong bila tidak diatur."""
    try:
        hook = st.secrets.get("feedback_webhook", "")
    except Exception:  # tidak ada file secrets
        hook = ""
    return hook or os.environ.get("FEEDBACK_WEBHOOK", "")


def save_feedback(row: dict, hook: str | None = None, csv_path: str | None = None) -> str:
    """Kirim masukan ke webhook (Google Sheets lewat Apps Script); tanpa webhook, simpan ke CSV lokal.
    Mengembalikan "webhook" atau "csv". Melempar error bila webhook gagal (jangan menelan diam-diam)."""
    hook = feedback_hook() if hook is None else hook
    if hook:
        req = urllib.request.Request(hook, data=json.dumps(row).encode(), headers={"Content-Type": "application/json"})
        body = urllib.request.urlopen(req, timeout=10).read().decode("utf-8", "replace")
        if '"ok":false' in body.replace(" ", "").lower():
            raise RuntimeError("webhook menolak masukan: " + body[:200])
        return "webhook"
    f = csv_path or path("data", "feedback.csv")
    new = not os.path.exists(f)
    with open(f, "a", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=list(row))
        if new:
            w.writeheader()
        w.writerow(row)
    return "csv"


def now_iso() -> str:
    return dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds")
