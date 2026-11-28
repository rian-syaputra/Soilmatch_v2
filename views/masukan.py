import streamlit as st

import core
import ui

ui.hero("Masukan & Ulasan", "Bantu kami memperbaiki Soilmatch.")


with st.form("masukan", clear_on_submit=True):
    nama = st.text_input("Nama (opsional)")
    rating = st.select_slider("Seberapa membantu Soilmatch?", options=[1, 2, 3, 4, 5], value=4,
                              format_func=lambda x: "⭐" * x)
    pesan = st.text_area("Masukan Anda", max_chars=1000, placeholder="Apa yang bagus? Apa yang perlu diperbaiki?")
    ok = st.form_submit_button("Kirim masukan", type="primary")

if ok:
    if not pesan.strip():
        st.error("Masukan masih kosong.")
    else:
        try:
            core.save_feedback(dict(waktu=core.now_iso(), nama=nama.strip(), rating=rating, pesan=pesan.strip()))
            st.success("Terima kasih! Masukan Anda sudah tercatat.")
        except Exception:
            st.error("Maaf, masukan belum bisa dikirim. Coba lagi nanti.")
