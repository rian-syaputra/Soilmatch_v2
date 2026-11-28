"""Smoke test: jalankan dari root proyek -> python -m pytest tests -q  (atau python tests/test_smoke.py)."""
import os, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(ROOT); sys.path.insert(0, ROOT)
from streamlit.testing.v1 import AppTest
import numpy as np, pandas as pd
import core

def run(page):
    at = AppTest.from_file(os.path.join(ROOT, "app.py"), default_timeout=120).run()
    if page != "views/rekomendasi.py":
        at = at.switch_page(page).run()
    assert not at.exception, [e.value for e in at.exception]
    return at

def test_pages():
    for p in ("views/rekomendasi.py", "views/panduan.py", "views/tentang.py", "views/masukan.py"):
        run(p)

def test_labels_match_dataset():
    assert core.crops()["keys"] == sorted(core.dataset().label.unique())

def test_images_exist():
    for im in core.crops()["imgs"]:
        assert im is None or os.path.exists(core.path("assets", "crops", im))

def test_accuracy_sample():
    d = core.dataset().sample(300, random_state=1)
    keys = core.crops()["keys"]
    hits = sum(int(np.argmax(core.predict(tuple(r))[0]) == keys.index(l))
               for r, l in zip(d[core.FEATURES].values.tolist(), d.label))
    assert hits / 300 > 0.9, hits / 300

def test_preset_changes_result():
    at = run("views/rekomendasi.py")
    at.button(key="pre_coffee").click().run()
    assert not at.exception
    assert any("Kopi" in s.value for s in at.subheader), [s.value for s in at.subheader]

def test_lstm_used_when_tensorflow_installed():
    """Bila TF ada, mesin HARUS LSTM. (Dulu fallback Naive Bayes diam-diam aktif karena TF_USE_LEGACY_KERAS.)"""
    import importlib.util
    if importlib.util.find_spec("tensorflow") is None:
        return
    assert core.predict(tuple(core.PARAMS_DEFAULTS))[1] == "LSTM"

def test_explain_status_and_tips():
    keys = core.crops()["keys"]
    i = keys.index("rice")
    ideal = core.preset_values("rice")
    df = core.explain(i, ideal)
    assert list(df.Status) == ["Ideal"] * 7 and core.tips_for(df) == []
    low = list(ideal); low[0] = 0.0           # nitrogen jauh di bawah rentang padi
    high = list(ideal); high[5] = 9.5         # pH jauh di atas rentang padi
    d2 = core.explain(i, low); d3 = core.explain(i, high)
    assert d2.Status[0] == "Rendah" and d3.Status[5] == "Tinggi"
    assert core.tips_for(d2) == [core.TIPS[("N", "Rendah")]]
    assert core.tips_for(d3) == [core.TIPS[("ph", "Tinggi")]]
    assert 0 <= core.fit_score(i, low) < 1 == core.fit_score(i, ideal)

def test_every_tip_key_exists():
    for p in core.PARAMS:
        for d in ("Rendah", "Tinggi"):
            assert (p["key"], d) in core.TIPS

def test_save_feedback_csv(tmp_path):
    f = str(tmp_path / "fb.csv")
    row = dict(waktu=core.now_iso(), nama="A", rating=5, pesan="bagus, \"sekali\"")
    assert core.save_feedback(row, hook="", csv_path=f) == "csv"
    assert core.save_feedback(row, hook="", csv_path=f) == "csv"
    lines = open(f, encoding="utf-8").read().splitlines()
    assert lines[0] == "waktu,nama,rating,pesan" and len(lines) == 3

def test_save_feedback_webhook():
    import http.server, json, threading
    got = []
    class H(http.server.BaseHTTPRequestHandler):
        def do_POST(self):
            got.append(json.loads(self.rfile.read(int(self.headers["Content-Length"]))))
            body = b'{"ok": %s}' % (b"false" if len(got) > 1 else b"true")
            self.send_response(200); self.end_headers(); self.wfile.write(body)
        def log_message(self, *a): pass
    srv = http.server.HTTPServer(("127.0.0.1", 0), H)
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    url = f"http://127.0.0.1:{srv.server_port}/exec"
    row = dict(waktu="t", nama="", rating=4, pesan="x")
    assert core.save_feedback(row, hook=url) == "webhook" and got[0] == row
    import pytest
    with pytest.raises(RuntimeError):          # webhook menjawab ok:false -> harus gagal, bukan diam
        core.save_feedback(row, hook=url)
    srv.shutdown()

def test_feedback_page_submits(tmp_path, monkeypatch):
    f = str(tmp_path / "fb.csv")
    real = core.save_feedback
    monkeypatch.setattr(core, "save_feedback", lambda row, **k: real(row, hook="", csv_path=f))
    at = run("views/masukan.py")
    at.text_area[0].set_value("Mantap")
    at.button[0].click().run()
    assert not at.exception and any("Terima kasih" in s.value for s in at.success), [e.value for e in at.error]

def test_images_are_inline_not_media_endpoint():
    html = __import__("ui").img_html("assets", "crops", "jute.png", alt="x")
    assert html.startswith('<img') and "data:image/png;base64," in html

if __name__ == "__main__":
    for n, f in list(globals().items()):
        if n.startswith("test_"):
            f(); print("ok", n)
