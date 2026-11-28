"""Gaya visual & komponen UI bersama (aman untuk tema terang maupun gelap)."""
from __future__ import annotations

import base64
import functools
import json

import streamlit as st

from core import path

CSS = """
<style>
.block-container{max-width:1100px;padding-top:2.2rem}
.sm-badge{display:inline-block;padding:.2rem .75rem;border-radius:999px;font-weight:600;font-size:.85rem;
  background:#1E7A44;color:#fff}   /* putih di #1E7A44 = 5.3:1, aman di tema terang & gelap */
.sm-hero{display:flex;gap:.9rem;align-items:center;margin-bottom:.4rem}
.sm-hero h1{margin:0;padding:0;font-size:2rem}
.sm-hero svg{width:52px;height:52px;flex:none}
.sm-sub{opacity:.75;margin:.1rem 0 1rem}
.sm-card{border:1px solid rgba(128,128,128,.28);border-radius:16px;padding:1rem 1.2rem;
  background:rgba(128,128,128,.06);height:100%}
.sm-card h4{margin:.1rem 0 .3rem}
.sm-muted{opacity:.7;font-size:.88rem}
.sm-chip-ok{color:#2E9E5B;font-weight:600}.sm-chip-low{color:#E08A00;font-weight:600}
.sm-social a{display:inline-flex;margin-right:.7rem;opacity:.8;transition:opacity .2s,transform .2s}
.sm-social a:hover{opacity:1;transform:translateY(-2px)}
.sm-social svg{width:22px;height:22px;fill:currentColor}
button[kind],.stButton>button{min-height:44px}           /* target sentuh >= 44px */
[role=tab],summary,[data-testid^="stPageLink"] a,[data-testid="stSidebarNavLink"]{min-height:44px!important;box-sizing:border-box}
[data-testid^="stPageLink"] a,[data-testid="stSidebarNavLink"],summary{display:flex;align-items:center}
.sm-social a{min-width:44px;min-height:44px;align-items:center;justify-content:center;margin-right:.2rem}
.sm-img{display:block;max-width:100%;height:auto;border-radius:12px}
.sm-bars{margin:.4rem 0 .2rem}
.sm-bars .t{font-weight:600;margin-bottom:.35rem}
.sm-bar{display:grid;grid-template-columns:5.5rem 1fr 3.2rem;gap:.6rem;align-items:center;margin:.35rem 0;font-size:.95rem}
.sm-bar .tr{height:14px;border-radius:7px;background:rgba(128,128,128,.22);overflow:hidden}
.sm-bar .fl{height:100%;border-radius:7px;background:#2E9E5B}
.sm-bar .v{text-align:right;font-variant-numeric:tabular-nums}
@media (max-width:640px){
  .block-container{padding:4rem .8rem 3rem}   /* ruang untuk header Streamlit yang fixed (60px) */
  .sm-hero h1{font-size:1.5rem}.sm-hero svg{width:40px;height:40px}
}
@media (prefers-reduced-motion:reduce){*{transition:none!important;animation:none!important}}
</style>
"""

LEAF_SVG = open(path("assets", "logo-mark.svg"), encoding="utf-8").read()
ICONS = {'instagram': 'M7.0301.084c-1.2768.0602-2.1487.264-2.911.5634-.7888.3075-1.4575.72-2.1228 1.3877-.6652.6677-1.075 1.3368-1.3802 2.127-.2954.7638-.4956 1.6365-.552 2.914-.0564 1.2775-.0689 1.6882-.0626 4.947.0062 3.2586.0206 3.6671.0825 4.9473.061 1.2765.264 2.1482.5635 2.9107.308.7889.72 1.4573 1.388 2.1228.6679.6655 1.3365 1.0743 2.1285 1.38.7632.295 1.6361.4961 2.9134.552 1.2773.056 1.6884.069 4.9462.0627 3.2578-.0062 3.668-.0207 4.9478-.0814 1.28-.0607 2.147-.2652 2.9098-.5633.7889-.3086 1.4578-.72 2.1228-1.3881.665-.6682 1.0745-1.3378 1.3795-2.1284.2957-.7632.4966-1.636.552-2.9124.056-1.2809.0692-1.6898.063-4.948-.0063-3.2583-.021-3.6668-.0817-4.9465-.0607-1.2797-.264-2.1487-.5633-2.9117-.3084-.7889-.72-1.4568-1.3876-2.1228C21.2982 1.33 20.628.9208 19.8378.6165 19.074.321 18.2017.1197 16.9244.0645 15.6471.0093 15.236-.005 11.977.0014 8.718.0076 8.31.0215 7.0301.0839m.1402 21.6932c-1.17-.0509-1.8053-.2453-2.2287-.408-.5606-.216-.96-.4771-1.3819-.895-.422-.4178-.6811-.8186-.9-1.378-.1644-.4234-.3624-1.058-.4171-2.228-.0595-1.2645-.072-1.6442-.079-4.848-.007-3.2037.0053-3.583.0607-4.848.05-1.169.2456-1.805.408-2.2282.216-.5613.4762-.96.895-1.3816.4188-.4217.8184-.6814 1.3783-.9003.423-.1651 1.0575-.3614 2.227-.4171 1.2655-.06 1.6447-.072 4.848-.079 3.2033-.007 3.5835.005 4.8495.0608 1.169.0508 1.8053.2445 2.228.408.5608.216.96.4754 1.3816.895.4217.4194.6816.8176.9005 1.3787.1653.4217.3617 1.056.4169 2.2263.0602 1.2655.0739 1.645.0796 4.848.0058 3.203-.0055 3.5834-.061 4.848-.051 1.17-.245 1.8055-.408 2.2294-.216.5604-.4763.96-.8954 1.3814-.419.4215-.8181.6811-1.3783.9-.4224.1649-1.0577.3617-2.2262.4174-1.2656.0595-1.6448.072-4.8493.079-3.2045.007-3.5825-.006-4.848-.0608M16.953 5.5864A1.44 1.44 0 1 0 18.39 4.144a1.44 1.44 0 0 0-1.437 1.4424M5.8385 12.012c.0067 3.4032 2.7706 6.1557 6.173 6.1493 3.4026-.0065 6.157-2.7701 6.1506-6.1733-.0065-3.4032-2.771-6.1565-6.174-6.1498-3.403.0067-6.156 2.771-6.1496 6.1738M8 12.0077a4 4 0 1 1 4.008 3.9921A3.9996 3.9996 0 0 1 8 12.0077', 'github': 'M12 .297c-6.63 0-12 5.373-12 12 0 5.303 3.438 9.8 8.205 11.385.6.113.82-.258.82-.577 0-.285-.01-1.04-.015-2.04-3.338.724-4.042-1.61-4.042-1.61C4.422 18.07 3.633 17.7 3.633 17.7c-1.087-.744.084-.729.084-.729 1.205.084 1.838 1.236 1.838 1.236 1.07 1.835 2.809 1.305 3.495.998.108-.776.417-1.305.76-1.605-2.665-.3-5.466-1.332-5.466-5.93 0-1.31.465-2.38 1.235-3.22-.135-.303-.54-1.523.105-3.176 0 0 1.005-.322 3.3 1.23.96-.267 1.98-.399 3-.405 1.02.006 2.04.138 3 .405 2.28-1.552 3.285-1.23 3.285-1.23.645 1.653.24 2.873.12 3.176.765.84 1.23 1.91 1.23 3.22 0 4.61-2.805 5.625-5.475 5.92.42.36.81 1.096.81 2.22 0 1.606-.015 2.896-.015 3.286 0 .315.21.69.825.57C20.565 22.092 24 17.592 24 12.297c0-6.627-5.373-12-12-12'}


def inject() -> None:
    st.markdown(CSS, unsafe_allow_html=True)


def site() -> dict:
    with open(path("data", "site.json"), encoding="utf-8") as f:
        return json.load(f)


def hero(title: str, subtitle: str = "") -> None:
    st.markdown(f'<div class="sm-hero">{LEAF_SVG}<h1>{title}</h1></div>'
                f'<div class="sm-sub">{subtitle}</div>', unsafe_allow_html=True)


def social_html() -> str:
    links = []
    for name, url in site().items():
        if name in ICONS and url:
            links.append(f'<a href="{url}" target="_blank" rel="noopener" aria-label="{name.title()}">'
                         f'<svg viewBox="0 0 24 24" role="img"><path d="{ICONS[name]}"/></svg></a>')
    return f'<div class="sm-social">{"".join(links)}</div>' if links else ""


def sidebar_footer() -> None:
    with st.sidebar:
        st.divider()
        st.caption("Ikuti Soilmatch")
        st.markdown(social_html(), unsafe_allow_html=True)
        st.caption("Dibuat oleh Padi Alliance · Goldfarb 3 · Orbit Future Academy")
        st.caption("Diperbarui dan dikembangkan ulang oleh **Rian Syaputra** · 28 Nov 2026")


@functools.lru_cache(maxsize=64)
def img_b64(*parts: str) -> str:
    with open(path(*parts), "rb") as f:
        return base64.b64encode(f.read()).decode()


def img_html(*parts: str, alt: str, width: int | None = None) -> str:
    """Gambar sebagai data URI. Menghindari endpoint media Streamlit yang error di beberapa versi 1.5x-1.6x."""
    mime = "image/jpeg" if parts[-1].lower().endswith((".jpg", ".jpeg")) else "image/png"
    w = f' style="width:{width}px"' if width else ""
    return f'<img class="sm-img" src="data:{mime};base64,{img_b64(*parts)}" alt="{alt}"{w}>'


def show_img(*parts: str, alt: str, width: int | None = None) -> None:
    st.markdown(img_html(*parts, alt=alt, width=width), unsafe_allow_html=True)


def bars_html(title: str, items: list[tuple[str, float]]) -> str:
    """Grafik batang sederhana (HTML/CSS): tinggi pasti, kontras terjaga di tema terang/gelap."""
    rows = "".join(
        f'<div class="sm-bar"><span>{n}</span><div class="tr" role="img" aria-label="{n} {v:.0f} persen">'
        f'<div class="fl" style="width:{max(v, 1.5):.1f}%"></div></div><span class="v">{v:.0f}%</span></div>'
        for n, v in items)
    return f'<div class="sm-bars"><div class="t">{title}</div>{rows}</div>'
