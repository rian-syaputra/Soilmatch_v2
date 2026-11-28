import streamlit as st

import core
import ui

ui.hero("Panduan Penggunaan", "Cara memakai Soilmatch dan cara mendapatkan tiap nilai parameter.")

st.subheader("Langkah singkat", anchor=False)
a, b = st.columns(2, gap="large")
with a:
    with st.container(border=True):
        st.markdown("**1. Isi parameter lahan**  \nGeser slider di bagian *Nutrisi tanah* dan *Tanah & iklim*. "
                    "Belum punya datanya? Pakai tombol *contoh cepat* untuk mencoba.")
        ui.show_img("assets", "guide", "panduan1.png", alt="Tangkapan layar slider parameter lahan")
with b:
    with st.container(border=True):
        st.markdown("**2. Baca hasilnya**  \nTanaman teratas muncul otomatis lengkap dengan alasan, "
                    "rentang ideal, dan saran penyesuaian. Hasil bisa diunduh sebagai PDF.")
        ui.show_img("assets", "guide", "panduan2.png", alt="Tangkapan layar hasil rekomendasi")
st.page_link("views/rekomendasi.py", label="Mulai coba sekarang", icon=":material/eco:")

st.subheader("Parameter dan alat ukurnya", anchor=False)
for i in range(0, len(core.PARAMS), 2):  # per baris agar urutan di HP tetap berurutan
    for col, prm in zip(st.columns(2, gap="medium"), core.PARAMS[i:i + 2]):
        with col:
            with st.container(border=True):
                unit = f" ({prm['unit']})" if prm["unit"] else ""
                st.markdown(f"**{prm['label']}{unit}**")
                st.write(prm["help"])
                st.caption(f"Alat ukur: {prm['tool']}  \nRentang input: {prm['lo']:g} – {prm['hi']:g}")
st.caption("Rentang input mengikuti data latih model. Nilai di luar rentang akan diberi peringatan pada hasil.")

st.subheader("Pertanyaan umum", anchor=False)
with st.expander("Seberapa akurat rekomendasinya?"):
    st.write("Model LSTM dilatih pada 2.200 data (22 tanaman) dan mencapai akurasi sekitar 96,6% pada data uji. "
             "Namun data berasal dari satu dataset terbuka, jadi hasil tetap perlu dicocokkan dengan kondisi lapangan.")
with st.expander("Mengapa ada persentase keyakinan?"):
    st.write("Itu peluang yang diberikan model. Bila beberapa tanaman punya peluang berdekatan, "
             "bandingkan semuanya lewat fitur *Bandingkan dengan tanaman lain*.")
with st.expander("Apakah ini menggantikan penyuluh pertanian?"):
    st.write("Tidak. Soilmatch adalah alat bantu keputusan. Untuk keputusan tanam skala besar, "
             "konsultasikan dengan penyuluh atau laboratorium tanah.")
