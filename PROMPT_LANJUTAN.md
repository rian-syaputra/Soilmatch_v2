# Prompt untuk agent lanjutan (salin seluruh isi file ini)

Kamu melanjutkan proyek **Soilmatch** (Streamlit + LSTM, rekomendasi tanaman, bahasa UI Indonesia). Kode ada di folder ini.

## Keadaan sekarang (sudah selesai dan lolos `python -m pytest tests -q`)
- Entry `app.py` (st.navigation), halaman di `views/` (rekomendasi, panduan, tentang, masukan), logika di `core.py`, gaya di `ui.py`.
- Model `models/lstm.h5` menerima input MENTAH shape (1,7,1); jangan menambah scaler (diuji: akurasi 97,8% mentah vs ~4% ter-scale). Urutan kelas = alfabetis (`data/crops.json: keys`).
- Fallback Naive Bayes bila TensorFlow tidak ada. Demo statis: `portfolio-demo/soilmatch-demo.html` dibangun oleh `tools/build_demo.py` dari `tools/demo_template.html`.

## Sudah dikerjakan pada putaran ini
- Cek visual di Chromium nyata (desktop 1280px, HP 360px, tema terang+gelap) dan perbaikan: judul tertutup header di HP, grafik top-3 kolaps, gambar rusak (endpoint media), tabel Panduan terpotong di HP, tema gelap mengikuti perangkat, kontras lencana, target sentuh >= 44px (tab, tautan, expander, ikon sosmed).
- `lstm.h5` diuji di Py3.11 + TF 2.15.1: dimuat, akurasi 97,8%. Bug `TF_USE_LEGACY_KERAS` diperbaiki; `pyarrow<25` dikunci.
- Webhook Masukan (`core.save_feedback`, `docs/apps_script_masukan.gs`), tes unit baru (explain, tips_for, feedback, LSTM wajib aktif bila TF ada). 12 tes lolos di Streamlit 1.60 dan 1.67, dengan dan tanpa TF.
- Screenshot Panduan diganti UI baru; ilustrasi Jute dibuat; demo statis dibangun ulang dan kontrasnya diperbaiki.

## Masih perlu input manusia
1. Isi data asli: `data/team.json` (jurusan, mentor), `data/site.json` (URL GitHub; Instagram sudah terisi), `data/testimonials.json` (masih contoh).
2. Logo final (`assets/logo-mark.svg` masih ikon sementara) dan, bila mau, foto/ilustrasi Jute pengganti.
3. Deploy Apps Script lalu isi `feedback_webhook`; uji kirim satu masukan nyata di Azure.
4. Konfirmasi di Azure bahwa log tidak memuat peringatan "LSTM tidak dimuat" (artinya LSTM aktif).

## Aturan
Pertahankan bahasa Indonesia, kontras >= 4.5:1, target sentuh >= 44px, tanpa `use_container_width` (pakai `width="stretch"`), jangan menambah dependensi berat, dan jalankan `python -m pytest tests -q` sebelum menyerahkan hasil. Setiap perubahan data di `data/crops.json` harus diikuti `python tools/build_demo.py`.
