import json

import streamlit as st

import core
import ui

ui.hero("Tentang Soilmatch", "Aplikasi rekomendasi tanaman untuk lahan pertanian.")
st.write("Soilmatch dibuat oleh kelompok **Padi Alliance (Goldfarb 3)** pada program Studi Independen di "
         "**Orbit Future Academy**. Aplikasi memprediksi tanaman yang cocok berdasarkan kondisi tanah dan "
         "lingkungan, agar petani dapat mengambil keputusan tanam dengan lebih yakin dan mengurangi risiko kerugian.")

p = st.columns(3, vertical_alignment="center")
for col, f in zip(p, ["mbkm.png", "aim.png", "orbit.jpg"]):
    with col:
        ui.show_img("assets", "partners", f, alt="Logo mitra " + f.split(".")[0])

st.markdown("<div style='height:.6rem'></div>", unsafe_allow_html=True)
st.subheader("Cara kerjanya", anchor=False)
m = st.columns(3)
for col, (t, d) in zip(m, [("📊 Data", "2.200 data, 22 tanaman, 7 parameter tanah dan iklim."),
                           ("🧠 Model", "LSTM dengan akurasi uji sekitar 96,6%."),
                           ("☁️ Layanan", "Streamlit di Microsoft Azure.")]):
    with col:
        with st.container(border=True):
            st.markdown(f"**{t}**")
            st.caption(d)

st.subheader("Tim pembuat", anchor=False)
team = json.load(open(core.path("data", "team.json"), encoding="utf-8"))
people = team["tim"] + ([team["mentor"]] if team.get("mentor") else [])
cols = st.columns(3)
for i, t in enumerate(people):
    with cols[i % 3]:
        with st.container(border=True):
            ui.show_img("assets", "team", t["foto"], alt="Foto " + t["nama"], width=96)
            st.markdown(f"**{t['nama']}**")
            st.caption(" · ".join(x for x in [t["peran"], t.get("jurusan", ""), t["kampus"]] if x))

st.subheader("Riwayat pembaruan", anchor=False)
with st.container(border=True):
    st.markdown("**Versi 2 · 28 November 2026 · dikembangkan ulang oleh Rian Syaputra**")
    st.markdown(
        "- Struktur proyek dirapikan: satu `app.py`, halaman di `views/`, logika di `core.py`.\n"
        "- Model LSTM dimuat sekali dan hasil di-cache, sehingga slider tidak lagi memuat ulang model.\n"
        "- Rentang input mengikuti data latih, dengan peringatan bila nilai di luar rentang.\n"
        "- Hasil kini menjelaskan alasan (nilai vs rentang ideal), saran penyesuaian, perbandingan tanaman, dan laporan PDF.\n"
        "- Tampilan responsif untuk HP, tema gelap, dan target sentuh minimal 44 px.\n")

st.subheader("Kata mereka", anchor=False)
tests = json.load(open(core.path("data", "testimonials.json"), encoding="utf-8"))
tc = st.columns(2)
for i, t in enumerate(tests):
    with tc[i % 2]:
        with st.container(border=True):
            st.markdown(f"“{t['isi']}”")
            st.caption(f"{t['nama']} · {t['peran']}" + ("  ·  *contoh tampilan*" if t.get("placeholder") else ""))
st.page_link("views/masukan.py", label="Kirim masukan Anda", icon=":material/rate_review:")
