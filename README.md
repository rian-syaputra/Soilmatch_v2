# Soilmatch (rescope v2)

Aplikasi rekomendasi tanaman berbasis Streamlit + model LSTM, sekarang lebih responsif, lebih informatif, dan siap didemokan di web portofolio.

## Jalankan lokal
```bash
pip install -r requirements.txt
streamlit run app.py
python -m pytest tests -q        # smoke test
```
Tanpa TensorFlow, aplikasi otomatis memakai model cadangan Naive Bayes dari dataset yang sama (ditandai di halaman hasil).

## Yang berubah
| Area | Sebelum | Sekarang |
|---|---|---|
| Performa | model LSTM dimuat ulang tiap slider digeser | dimuat sekali (`st.cache_resource`), prediksi di-cache |
| Struktur | file ganda di root dan `app/`, path Windows, `XB.model` hilang | satu entry `app.py`, halaman di `views/`, logika di `core.py` |
| Input | N, P, K dibatasi 0–100 "%" | rentang sesuai data latih (N≤140, P≤145, K≤205), pH dan hujan dibatasi |
| Hasil | 1 tanaman + teks panjang terjemahan | kartu hasil, top-3, alasan (nilai vs rentang ideal), saran penyesuaian, bandingkan tanaman, PDF |
| Label | Jute berlabel "Wortel", Chickpea memakai gambar salad | label dan gambar diperbaiki (Jute memakai ilustrasi baru `assets/crops/jute.png`, bisa diganti) |
| Tema | `config.toml` di root (tidak terbaca) | `.streamlit/config.toml` dengan `[theme.light]`/`[theme.dark]` (otomatis mengikuti perangkat), CSS aman untuk keduanya |
| Halaman | Panduan, Tentang | + parameter dan alat ukur, tim, mitra, testimoni, halaman Masukan, ikon sosmed di sidebar |
| CI/CD | actions v2 (sudah usang) | actions v4 + smoke test; `.streamlit/` ikut terkirim |

**Verifikasi model:** input mentah (tanpa scaling) memberi akurasi 97,8% pada seluruh dataset, sedangkan input yang di-scale turun ke ~4%. Jadi aplikasi sengaja tidak memakai scaler. Pemetaan label alfabetis juga terkonfirmasi oleh hasil ini.

## Catatan teknis penting
- **LSTM benar-benar aktif di Python 3.11 + TF 2.15** (diuji: muat OK, akurasi mentah 97,8%). Sebelumnya `TF_USE_LEGACY_KERAS=1` membuat TensorFlow gagal diimpor (butuh paket `tf_keras`) sehingga Naive Bayes diam-diam dipakai. Kini flag hanya dipasang bila `tf_keras` ada, dan alasan fallback dicatat di log (`soilmatch`). Halaman hasil menampilkan "Mesin prediksi: ..." untuk memastikannya.
- **Python 3.13**: TF 2.15 tidak punya build untuk 3.12+, jadi `requirements.txt` memakai penanda versi Python (3.13 -> TF >= 2.20 + `tf_keras`). Diuji di 3.13: LSTM dimuat, akurasi 97,8%, 12 tes lolos. Tanpa `tf_keras`, Keras 3 gagal memuat `lstm.h5` dan aplikasi jatuh ke Naive Bayes.
- `pyarrow<25` (khusus Python < 3.12) dikunci karena pyarrow terbaru mewajibkan NumPy 2, sedangkan TF 2.15 butuh NumPy<2.
- Gambar disajikan sebagai data URI (`ui.show_img`), bukan `st.image`: endpoint media Streamlit 1.60 melempar error ASGI sehingga gambar rusak.
- Grafik top-3 memakai batang HTML/CSS (`ui.bars_html`); grafik Altair mengecil menjadi ~2 px di Streamlit 1.60.
- Demo statis memakai Naive Bayes, jadi persentasenya bisa berbeda dari aplikasi (LSTM) untuk input yang sama.

## Masukan -> Google Sheets
1. Buat Google Sheet, buka Extensions > Apps Script, tempel `docs/apps_script_masukan.gs`.
2. Deploy sebagai Web app (Execute as: Me, akses: Anyone), salin URL `/exec`.
3. Isi `feedback_webhook` di `.streamlit/secrets.toml`, atau `FEEDBACK_WEBHOOK` di App Settings Azure.
Jika webhook menjawab `{"ok":false}` atau gagal, pengguna melihat pesan gagal (tidak diam-diam hilang). Tanpa webhook, masukan ke `data/feedback.csv`.

## Demo untuk web portofolio
`portfolio-demo/soilmatch-demo.html` = demo statis satu file (offline, tanpa server, tema terang/gelap otomatis).
Salin folder `portfolio-demo/` ke situs Anda dan tempel blok dari `portfolio-demo/embed-snippet.html`.
Regenerasi demo setelah mengubah data: `python tools/build_demo.py`.

## Deploy Azure
Push ke branch `master`; workflow membangun dan men-deploy. Startup command: `sh startup.sh`.
Untuk Masukan yang awet di Azure, isi `feedback_webhook` (URL Google Apps Script) di App Settings / `.streamlit/secrets.toml`; tanpa itu masukan disimpan ke `data/feedback.csv` (hilang saat redeploy).

## Perlu Anda isi (data tidak ada di ZIP asli)
- `data/team.json`: jurusan tiap anggota dan mentor (field `mentor`).
- `data/site.json`: URL Instagram/GitHub asli (ikon hanya muncul bila URL terisi).
- `data/testimonials.json`: testimoni asli (isi contoh ditandai "contoh tampilan").
- Logo final bila ingin diganti (`assets/logo-mark.svg`). Screenshot Panduan sudah diganti dengan UI baru (ambil ulang bila tampilan berubah).
