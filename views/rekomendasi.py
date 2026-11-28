import numpy as np
import pandas as pd
import streamlit as st

import core
import ui

C = core.crops()
NAMES, KEYS = C["names"], C["keys"]
PRESETS = {"Padi": "rice", "Kopi": "coffee", "Apel": "apple", "Pisang": "banana", "Jagung": "maize"}


def apply_preset(key: str) -> None:
    for p, v in zip(core.PARAMS, core.preset_values(key)):
        st.session_state[f"v_{p['key']}"] = v


for p in core.PARAMS:  # nilai awal (hanya sekali)
    st.session_state.setdefault(f"v_{p['key']}", p["default"])

top = st.columns([5, 1], vertical_alignment="center")
with top[0]:
    ui.hero("Rekomendasi Tanaman", "Masukkan kondisi lahan Anda, Soilmatch menyarankan tanaman yang paling cocok.")
with top[1]:
    st.page_link("views/panduan.py", label="Panduan", icon=":material/help:", help="Cara mengukur tiap parameter")

st.caption("Coba contoh cepat:")
cols = st.columns(len(PRESETS))
for col, (label, key) in zip(cols, PRESETS.items()):
    col.button(label, key=f"pre_{key}", on_click=apply_preset, args=(key,), width="stretch")

left, right = st.columns([5, 6], gap="large")

with left:
    with st.container(border=True):
        t1, t2 = st.tabs(["🧪 Nutrisi tanah", "🌤️ Tanah & iklim"])
        for p in core.PARAMS:
            with (t1, t2)[p["tab"]]:
                unit = f" ({p['unit']})" if p["unit"] else ""
                st.slider(p["label"] + unit, p["lo"], p["hi"], step=p["step"], key=f"v_{p['key']}",
                          help=f"{p['help']}\n\nAlat ukur: {p['tool']}.")
        st.caption("Tidak tahu cara mengukur? Lihat halaman Panduan.")

values = tuple(float(st.session_state[f"v_{p['key']}"]) for p in core.PARAMS)
probs, engine = core.predict(values)
order = np.argsort(probs)[::-1]
best = int(order[0])
conf = float(probs[best] * 100)
name, ringkas = NAMES[best], C["ringkas"][best]
df = core.explain(best, values)
tips = core.tips_for(df)

with right:
    with st.container(border=True):
        c_img, c_txt = st.columns([1, 2], vertical_alignment="center")
        with c_img:
            img = C["imgs"][best]
            if img:
                ui.show_img("assets", "crops", img, alt=f"Gambar tanaman {name}", width=200)
            else:
                st.markdown("<div style='font-size:4rem;text-align:center'>🌿</div>", unsafe_allow_html=True)
        with c_txt:
            st.markdown(f'<span class="sm-badge">Rekomendasi utama · {conf:.0f}% yakin</span>', unsafe_allow_html=True)
            st.subheader(name, anchor=False)
            st.write(f"Tanah Anda cocok ditanami **{name}**. {name} {ringkas}")
        if conf < 60:
            st.info("Beberapa tanaman hampir sama cocok. Bandingkan alternatifnya di bawah.")
        bad = core.out_of_range(values)
        if bad:
            st.warning("Nilai " + ", ".join(bad) + " berada di luar rentang data latih, jadi hasil kurang bisa diandalkan.")

    st.markdown(ui.bars_html("3 tanaman teratas", [(NAMES[i], float(probs[i]) * 100) for i in order[:3]]),
                unsafe_allow_html=True)

st.subheader(f"Mengapa {name} cocok?", anchor=False)
st.caption("Nilai Anda dibandingkan dengan rentang ideal tanaman ini (persentil 10–90 dari data latih).")
shown = df[["Parameter", "Nilai", "Ideal", "Status"]].copy()
shown["Status"] = shown["Status"].map({"Ideal": "✅ Ideal", "Rendah": "⬇️ Rendah", "Tinggi": "⬆️ Tinggi"})
st.table(shown.set_index("Parameter"))
if tips:
    with st.expander(f"Saran penyesuaian ({len(tips)})", expanded=True):
        for t in tips:
            st.markdown(f"- {t}")
        st.caption("Saran bersifat umum. Konsultasikan dengan penyuluh pertanian setempat.")
else:
    st.success("Semua parameter berada dalam rentang ideal.")

with st.expander("Bandingkan dengan tanaman lain"):
    pick = st.multiselect("Pilih hingga 3 tanaman", NAMES, default=[NAMES[i] for i in order[1:3]], max_selections=3)
    rows = [dict(Tanaman=NAMES[best] + " (utama)", **{"Peluang model": f"{conf:.0f}%", "Parameter ideal": f"{core.fit_score(best, values)*7:.0f}/7"})]
    for n in pick:
        i = NAMES.index(n)
        rows.append({"Tanaman": n, "Peluang model": f"{probs[i]*100:.0f}%", "Parameter ideal": f"{core.fit_score(i, values)*7:.0f}/7"})
    st.table(pd.DataFrame(rows).set_index("Tanaman"))

pdf = core.report_pdf(name, conf, ringkas, df, tips)
if pdf:
    st.download_button("Unduh laporan (PDF)", pdf, file_name=f"soilmatch-{KEYS[best]}.pdf", mime="application/pdf",
                       icon=":material/download:")
st.caption(f"Mesin prediksi: {engine}. Rekomendasi bersifat pendukung keputusan, bukan pengganti penyuluh pertanian.")
if engine != "LSTM":
    st.warning("TensorFlow tidak tersedia, aplikasi memakai model cadangan Naive Bayes dari dataset yang sama.")
