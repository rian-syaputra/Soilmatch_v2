"""Bangun portfolio-demo/soilmatch-demo.html (statis, offline, tanpa server).
Jalankan dari root proyek:  python tools/build_demo.py
Mesin demo = Gaussian Naive Bayes dari dataset yang sama (hasil identik dengan mode cadangan aplikasi)."""
import json, os, sys, warnings
warnings.filterwarnings("ignore")
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
import core  # noqa: E402

keys = core.crops()["keys"]
c = core.crops()
g = core.stats()
gnb = core._fit_gnb()
data = dict(
    keys=keys, names=c["names"], imgs=c["imgs"], ringkas=c["ringkas"],
    params=[{k: p[k] for k in ("key", "label", "unit", "lo", "hi", "step", "default", "tool", "help")} for p in core.PARAMS],
    mean=gnb["mean"].round(4).tolist(), var=gnb["var"].round(4).tolist(), logp=gnb["logp"].round(6).tolist(),
    ideal_lo=[[round(float(g["lo"].loc[k, f]), 1) for f in core.FEATURES] for k in keys],
    ideal_hi=[[round(float(g["hi"].loc[k, f]), 1) for f in core.FEATURES] for k in keys],
    presets={n: core.preset_values(k) for n, k in {"Padi": "rice", "Kopi": "coffee", "Apel": "apple", "Pisang": "banana", "Jagung": "maize"}.items()},
    tips={f"{k[0]}|{k[1]}": v for k, v in core.TIPS.items()},
    live=core.__dict__.get("LIVE", "") or json.load(open(core.path("data", "site.json")))["live_url"],
)

TEMPLATE = open(os.path.join(ROOT, "tools", "demo_template.html"), encoding="utf-8").read()
html = TEMPLATE.replace("/*__DATA__*/null", json.dumps(data, ensure_ascii=False, separators=(",", ":")))
out = os.path.join(ROOT, "portfolio-demo", "soilmatch-demo.html")
open(out, "w", encoding="utf-8").write(html)
print("ditulis:", out, f"{len(html)/1024:.0f} KB")
