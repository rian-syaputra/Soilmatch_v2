"""Entry point Soilmatch. Jalankan: streamlit run app.py"""
import streamlit as st

import ui

st.set_page_config(page_title="Soilmatch · Rekomendasi Tanaman", page_icon="🌱Soilmatch", layout="wide",
                   initial_sidebar_state="auto")
st.logo("assets/logo-mark.svg", size="large")
ui.inject()

pages = [
    st.Page("views/rekomendasi.py", title="Rekomendasi", icon=":material/eco:", default=True),
    st.Page("views/panduan.py", title="Panduan", icon=":material/help:"),
    st.Page("views/tentang.py", title="Tentang", icon=":material/info:"),
    st.Page("views/masukan.py", title="Masukan", icon=":material/rate_review:"),
]
page = st.navigation(pages)
ui.sidebar_footer()
page.run()
