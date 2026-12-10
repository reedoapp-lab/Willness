"""Builds the browser version of Fit Planner 2027 (one HTML file per edition).

Uses the same recipe and quote data as build_fitness.py, so the web and PDF
editions stay in sync. Tick and cross boxes and notes save in the browser
(localStorage). Printing uses print styles designed for A4 paper.

Run: python3 build_html.py
"""
import base64
import datetime as dt
import html
import json
import math
import os
import re

from build_fitness import (EDITIONS, MONTH_NAMES, MONTH_QUOTES, RECIPES, SEASONS,
                           WEEK_QUOTES, mondays_2027, season_of)

HERE = os.path.dirname(os.path.abspath(__file__))
esc = html.escape

import sys as _sys
_sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fx import FX_CSS, FX_JS, COOK_CSS, COOK_JS, PREMIUM_CSS, dumbbell_cursor  # noqa: E402
from extra_recipes import EXTRA  # noqa: E402

# Browser planners show five recipes per season; the PDFs keep their original four.
BROWSER_RECIPES = {d: {s_: RECIPES[d][s_] + EXTRA[d][s_] for s_ in SEASONS} for d in RECIPES}

# Logo embedded as a data URI so every HTML file works offline on its own.
with open(os.path.join(HERE, "assets", "willness-logo.png"), "rb") as _fh:
    LOGO_SRC = "data:image/png;base64," + base64.b64encode(_fh.read()).decode("ascii")

CSS = """
@import url('https://fonts.googleapis.com/css2?family=Caveat+Brush&family=Nunito:wght@400;600;800&display=swap');
:root { --ink:#2b2b2b; --soft:#6b6b6b; --paper:#fffdf8; --line:#e4dccb; }
* { box-sizing: border-box; }
html { scroll-behavior: smooth; }
body { margin:0; font-family: 'Nunito', 'Segoe UI', system-ui, sans-serif; font-size:17px;
  line-height:1.55; color:var(--ink); background:#f6f2ea; }
h1,h2,h3,h4 { font-family:'Caveat Brush', 'Permanent Marker', Georgia, serif; line-height:1.2; margin:0 0 .4em; }
h2 { font-size:2rem; color:var(--main); }
h3 { font-size:1.3rem; }
h4 { font-size:1.05rem; margin-top:1.2em; color:var(--main); }
a { color:var(--main); }
.hero { background: var(--main); color:#fff; padding:44px 24px 110px; text-align:center; position:relative; overflow:hidden; }
.hero::before, .hero::after { content:""; position:absolute; border-radius:50%; background:rgba(255,255,255,.12); }
.hero::before { width:360px; height:360px; right:-120px; top:-140px; }
.hero::after { width:240px; height:240px; left:-90px; bottom:-120px; }
.logo-plate { display:block; width:fit-content; background:#fff; border-radius:26px; padding:14px 26px 10px; margin:4px auto 0; box-shadow:0 12px 34px rgba(0,0,0,.22); }
.logo-plate img { display:block; width:min(400px, 78vw); height:auto; }
.nav-logo { height:30px; width:auto; }
.hero .kicker { letter-spacing:.14em; font-weight:800; font-size:.85rem; opacity:.9; }
.hero h1 { font-size: clamp(2.6rem, 7vw, 4.4rem); margin:.2em 0 0; }
.hero .year { font-family:'Caveat Brush', 'Permanent Marker', Georgia, serif; font-weight:400; font-size: clamp(3.4rem, 10vw, 6.4rem); line-height:1; }
.badge { display:inline-block; background:#fff; color:var(--main); font-weight:800; padding:6px 18px; border-radius:999px; margin-top:10px; }
.hero svg { display:block; margin:14px auto 0; }
.hero .quote { font-family:'Caveat Brush', 'Permanent Marker', Georgia, serif; font-style:italic; font-size:1.25rem; margin-top:18px; opacity:.97; }
.topnav { position:sticky; top:0; z-index:10; background:#fff; border-bottom:4px solid var(--main);
  display:flex; flex-wrap:wrap; gap:6px 10px; align-items:center; padding:6px 14px; font-weight:800; font-size:.92rem; box-shadow:0 4px 14px rgba(0,0,0,.06); }
.topnav label { font-size:.92rem; }
section, details.week { scroll-margin-top:72px; }
.topnav a { text-decoration:none; color:var(--ink); padding:4px 8px; border-radius:8px; }
.topnav a:hover { background:var(--tint); }
.topnav select, .topnav button { font:inherit; font-size:.88rem; padding:4px 8px; border-radius:8px; border:2px solid var(--main); background:#fff; color:var(--ink); cursor:pointer; }
.topnav .spacer { flex:1; }
main { max-width: 980px; margin: 0 auto; padding: 22px 18px 60px; }
.card { background:var(--paper); border-radius:18px; padding:26px 24px; margin:0 0 26px; box-shadow:0 2px 0 var(--line), 0 10px 30px rgba(0,0,0,.05); }
.stats { display:grid; grid-template-columns: repeat(3, 1fr); gap:12px; margin:28px 18px 26px; position:relative; }
.stat { background:#fff; border-radius:16px; padding:16px; text-align:center; box-shadow:0 6px 20px rgba(0,0,0,.08); }
.stat b { display:block; font-family:'Caveat Brush', 'Permanent Marker', Georgia, serif; font-size:2rem; color:var(--main); }
.stat span { color:var(--soft); font-weight:700; font-size:.9rem; }
.legend { display:flex; gap:18px; flex-wrap:wrap; align-items:center; margin-top:10px; font-weight:700; }
.tk { position:relative; white-space:nowrap; display:inline-flex; align-items:center; gap:8px; cursor:pointer; user-select:none; }
.tk input { position:absolute; opacity:0; width:0; height:0; pointer-events:none; }
.tk .box { width:26px; height:26px; border-radius:7px; border:2.5px solid var(--main); display:inline-flex; align-items:center; justify-content:center; background:#fff; font-weight:900; font-size:17px; color:#fff; transition: transform .12s ease; flex:none; }
.tk:hover .box { transform: scale(1.08); }
.tk input:focus-visible + .box { outline:3px solid var(--tint); outline-offset:2px; }
.tk input:checked + .box { background:var(--main); }
.tk input:checked + .box::before { content:"✓"; }
.tk.cross input:checked + .box { background:#7a7a7a; border-color:#7a7a7a; }
.tk.cross .box { border-color:#7a7a7a; color:#7a7a7a; }
.tk.cross input:checked + .box::before { content:"✗"; }
.tk:not(.cross) input:not(:checked) + .box::before { content:""; }
.field { display:block; width:100%; font:inherit; color:var(--ink); background:#fff; border:2px solid var(--line); border-radius:10px; padding:8px 10px; }
.field:focus { outline:3px solid var(--tint); border-color:var(--main); }
textarea.field { min-height:90px; resize:vertical; }
.grid2 { display:grid; grid-template-columns: 1fr 1fr; gap:14px 22px; }
.grid2 label { display:block; font-weight:800; margin-bottom:4px; }
.seasons-title { display:flex; align-items:center; gap:12px; }
.pill { font-family:'Nunito', 'Segoe UI', system-ui, sans-serif; display:inline-block; color:#fff; font-weight:800; font-size:.8rem; padding:3px 12px; border-radius:999px; letter-spacing:.04em; }
.recipes { display:grid; grid-template-columns: repeat(auto-fill, minmax(290px, 1fr)); gap:18px; }
.recipe { background:#fff; border-radius:16px; padding:16px; border:2px solid var(--tint); display:flex; flex-direction:column; gap:10px; }
.rhead { display:flex; gap:12px; align-items:center; }
.rhead svg { width:110px; height:auto; flex:none; }
.rhead h3 { margin:0; font-size:1.15rem; }
.macros { display:flex; flex-wrap:wrap; gap:6px; margin-top:6px; }
.macros span { background:var(--tint); color:var(--ink); font-weight:800; font-size:.8rem; padding:3px 8px; border-radius:8px; }
.macros span b { color:var(--main); }
.ing { margin:0; padding-left:18px; font-size:.95rem; }
.ing li { margin:2px 0; }
.recipe .actions { display:flex; flex-wrap:wrap; gap:14px; align-items:center; font-weight:800; }
.recipe .rating { width:70px; }
details.more summary { cursor:pointer; font-weight:800; color:var(--main); }
details.more p { margin:8px 0; }
.weeks-list details.week { background:#fff; border-radius:16px; margin:0 0 14px; border:2px solid var(--line); overflow:hidden; scroll-margin-top:84px; }
details.week > summary { cursor:pointer; list-style:none; padding:14px 18px; font-family:'Caveat Brush', 'Permanent Marker', Georgia, serif; font-weight:800; font-size:1.2rem; background:var(--tint); display:flex; align-items:center; gap:12px; flex-wrap:wrap; }
details.week > summary::-webkit-details-marker { display:none; }
details.week > summary::after { content:"▾"; margin-left:auto; color:var(--main); }
details.week[open] > summary::after { content:"▴"; }
.wbody { padding: 6px 18px 20px; }
.quote-box { font-family:'Caveat Brush', 'Permanent Marker', Georgia, serif; font-style:italic; text-align:center; font-size:1.1rem; padding:12px 16px; border-radius:12px; background:var(--tint); margin:12px 0; }
table.t { width:100%; border-collapse:collapse; font-size:.95rem; }
table.t th { text-align:left; font-weight:800; color:var(--soft); font-size:.8rem; text-transform:uppercase; letter-spacing:.05em; padding:6px 4px; border-bottom:2px solid var(--line); }
table.t td { padding:6px 4px; border-bottom:1px solid var(--line); vertical-align:middle; }
table.t td .field { padding:6px 8px; font-size:.95rem; }
table.t td.c { text-align:center; width:44px; }
table.t td:first-child { white-space:nowrap; }
ul.groc li.gl { display:flex; align-items:center; gap:10px; margin:6px 0; }
ul.groc li.gl .field { flex:1; }
.habits td.c { width:38px; }
.habits .tk .box { width:22px; height:22px; font-size:14px; }
.sugg { background:var(--tint); border-radius:12px; padding:10px 14px; margin-bottom:10px; font-weight:700; }
.bar { height:12px; background:var(--line); border-radius:999px; overflow:hidden; margin-top:8px; }
.bar i { display:block; height:100%; width:0; background:var(--main); transition: width .3s ease; }
.pad-help { color:var(--soft); margin:-4px 0 12px; }
.notepad { display:block; width:100%; min-height:560px; resize:vertical; font:inherit; font-size:1.08rem; line-height:32px;
  padding:6px 18px 6px 64px; border:2px solid var(--line); border-radius:14px; color:var(--ink); background-color:#fffef9;
  background-image: linear-gradient(90deg, transparent 52px, #f0a3a3 52px, #f0a3a3 53px, transparent 53px),
    repeating-linear-gradient(to bottom, transparent 0, transparent 31px, #d8cfbb 31px, #d8cfbb 32px);
  background-attachment: local; background-position: 0 6px; transition: border-color .18s ease, box-shadow .18s ease; }
.notepad:hover { border-color: var(--main); }
.notepad:focus { outline:none; border-color: var(--main); box-shadow: 0 0 0 4px var(--tint); }
.notepad::placeholder { color:#9b9384; }
.brand { font-family:'Caveat Brush', 'Permanent Marker', Georgia, serif; color:var(--main); font-size:1.1rem; margin-right:6px; }
.print-foot { display:none; }
.foot { text-align:center; color:var(--soft); font-size:.9rem; margin-top:30px; }
.noprint { }
@media (max-width: 640px) { .stats { grid-template-columns:1fr; margin-top:20px; } .grid2 { grid-template-columns:1fr; } }

@media print {
  @page { size: A4; margin: 12mm; }
  body { background:#fff; font-size:11.5pt; -webkit-print-color-adjust: exact; print-color-adjust: exact; }
  .topnav, .noprint, .stats, .foot { display:none !important; }
  main { max-width:none; padding:0; }
  .card, .recipe, details.week, .stat { box-shadow:none !important; }
  .card { padding:0; margin:0 0 6mm; background:#fff; border-radius:0; }
  .hero { padding: 28mm 10mm 30mm; min-height: 273mm; display:flex; flex-direction:column; justify-content:center; break-after: page; }
  .hero svg { margin-top:8mm; }
  .section-break { break-before: page; }
  .recipes { grid-template-columns: 1fr 1fr; gap:6mm; }
  .recipe { break-inside: avoid; border:1px solid #bbb; }
  .recipes .recipe .actions .field, .field { border:none; border-bottom:1px solid #777; border-radius:0; background:transparent; padding:2px 0; }
  .tk .box { width:5mm; height:5mm; font-size:11pt; border-width:1px; }
  details.week { break-inside: avoid-page; }
  details.week > summary { background: var(--tint) !important; }
  .week-page { break-before: page; }
  table.t td { padding:3px 3px; }
  .notepad { border:1px solid #bbb; min-height:180mm; }
  .pad-help { display:none; }
  .print-foot { display:block; position:fixed; bottom:0; left:0; right:0; text-align:center; font-size:9pt; color:#777; }
}
"""

JS = """
(function(){
  const KEY = document.body.dataset.key;
  const SYNC = document.body.dataset.sync || '';   // set when served by the member app
  let state = {};
  try { state = JSON.parse(localStorage.getItem(KEY) || '{}'); } catch(e) { state = {}; }
  let timer = null;
  const pushServer = () => {
    if (!SYNC) return;
    clearTimeout(timer);
    timer = setTimeout(() => {
      fetch(SYNC, { method: 'PUT', credentials: 'same-origin',
        headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(state) })
        .catch(() => {});
    }, 400);
  };
  const save = () => { try { localStorage.setItem(KEY, JSON.stringify(state)); } catch(e) {} pushServer(); refreshStats(); };
  const applyState = () => {
    document.querySelectorAll('[data-id]').forEach(el => {
      const id = el.dataset.id;
      if (state[id] === undefined) return;
      if (el.type === 'checkbox') el.checked = !!state[id]; else el.value = state[id];
    });
    refreshStats();
  };
  document.querySelectorAll('[data-id]').forEach(el => {
    const id = el.dataset.id;
    if (el.type === 'checkbox') {
      el.addEventListener('change', () => { state[id] = el.checked; save(); });
    } else {
      el.addEventListener('input', () => { state[id] = el.value; save(); });
    }
  });
  applyState();
  if (SYNC) {
    fetch(SYNC, { credentials: 'same-origin' })
      .then(r => r.ok ? r.json() : Promise.reject(r.status))
      .then(serverState => { state = Object.assign({}, state, serverState || {}); applyState(); })
      .catch(() => {});
  }
  function refreshStats(){
    const count = (sel) => [...document.querySelectorAll(sel)].filter(el => el.checked).length;
    const total = (sel) => document.querySelectorAll(sel).length;
    const sessions = count('input[data-kind=done]');
    const sTotal = total('input[data-kind=done]');
    // meals prepped = weekly prep ticks + recipes marked "Tried it"
    const preps = count('input[data-kind=prep]') + count('input[data-kind=recipe][data-id$="-tried"]');
    const habits = count('input[data-kind=habit]');
    const hTotal = total('input[data-kind=habit]');
    document.getElementById('st-sessions').textContent = sessions + ' / ' + sTotal;
    document.getElementById('st-preps').textContent = preps;
    document.getElementById('st-habits').textContent = habits + ' / ' + hTotal;
    const pct = sTotal ? Math.round(100 * sessions / sTotal) : 0;
    document.getElementById('st-bar').style.width = pct + '%';
  }
  refreshStats();
  // Printing: open every week so all pages print.
  const openAll = (v) => document.querySelectorAll('details').forEach(d => d.open = v);
  window.addEventListener('beforeprint', () => openAll(true));
  window.addEventListener('afterprint', () => openAll(false));
  const jump = document.getElementById('week-jump');
  if (jump) jump.addEventListener('change', e => {
    const d = document.getElementById('w' + e.target.value);
    if (d) { d.open = true; d.scrollIntoView({behavior:'smooth', block:'start'}); }
  });
  const printBtn = document.getElementById('print-btn');
  if (printBtn) printBtn.addEventListener('click', () => window.print());
  const reset = document.getElementById('reset-btn');
  if (reset) reset.addEventListener('click', () => {
    if (confirm('Clear all ticks and notes saved in this browser for this edition?')) {
      localStorage.removeItem(KEY); state = {}; if (SYNC) { fetch(SYNC, {method:'PUT', credentials:'same-origin', headers:{'Content-Type':'application/json'}, body:'{}'}).finally(() => location.reload()); } else { location.reload(); }
    }
  });
})();
"""


# ---------- SVG artwork (same rules as the PDF artwork) ----------

def _f(v):
    return f"{v:.1f}"


def svg_ellipse(x, y, rx, ry, col):
    return f'<ellipse cx="{_f(x)}" cy="{_f(y)}" rx="{_f(rx)}" ry="{_f(ry)}" fill="{col}"/>'


def svg_circle(x, y, r, col):
    return f'<circle cx="{_f(x)}" cy="{_f(y)}" r="{_f(r)}" fill="{col}"/>'


def svg_box(x, y, w, h, col):
    return (f'<rect x="{_f(x - w / 2)}" y="{_f(y - h / 2)}" width="{_f(w)}" height="{_f(h)}" '
            f'rx="{_f(min(w, h) * 0.3)}" fill="{col}"/>')


def svg_leaf(x, y, s, col):
    d = (f"M{_f(x)} {_f(y)} C{_f(x - 0.45 * s)} {_f(y + 0.5 * s)} {_f(x - 0.15 * s)} {_f(y + 1.15 * s)} "
         f"{_f(x + 0.5 * s)} {_f(y + 1.3 * s)} C{_f(x + 1.05 * s)} {_f(y + 1.1 * s)} "
         f"{_f(x + 1.35 * s)} {_f(y + 0.5 * s)} {_f(x)} {_f(y)} Z")
    vein = (f'<line x1="{_f(x)}" y1="{_f(y)}" x2="{_f(x + 0.5 * s)}" y2="{_f(y + 1.15 * s)}" '
            f'stroke="#fff" stroke-width="{_f(max(1, s * 0.05))}"/>')
    return f'<path d="{d}" fill="{col}"/>{vein}'


def meal_svg(recipe, main):
    """Cartoon bowl as inline SVG. Local coordinates are y-up, flipped by a transform."""
    t = (recipe["name"] + " " + " ".join(recipe["ing"])).lower()

    def has(*words):
        return any(w in t for w in words)

    s = 50.0
    cx, cy = 0.0, 0.0
    parts = []
    body = (f"M{_f(cx - s)} {_f(cy)} C{_f(cx - s)} {_f(cy - 0.9 * s)} {_f(cx - 0.5 * s)} {_f(cy - s)} "
            f"{_f(cx)} {_f(cy - s)} C{_f(cx + 0.5 * s)} {_f(cy - s)} {_f(cx + s)} {_f(cy - 0.9 * s)} "
            f"{_f(cx + s)} {_f(cy)} Z")
    parts.append(f'<path d="{body}" fill="#fff" stroke="{main}" stroke-width="3"/>')

    base = "#F4EFE3"
    if has("rice", "risotto"):
        base = "#F5EBD3"
    elif has("quinoa"):
        base = "#E9D9A6"
    elif has("pasta", "orzo", "shell", "spaghetti", "noodle", "soba", "bolognese"):
        base = "#F2D27A"
    elif has("bread", "sourdough", "toast", "wrap", "pancake", "couscous", "bulgur", "farro", "barley"):
        base = "#D9A366"
    parts.append(f'<ellipse cx="{_f(cx)}" cy="{_f(cy + 0.1 * s)}" rx="{_f(s)}" ry="{_f(0.3 * s)}" '
                 f'fill="{base}" stroke="{main}" stroke-width="2"/>')

    px, py = cx, cy + 0.25 * s
    if has("chicken"):
        parts.append(svg_ellipse(px - 0.12 * s, py, 0.24 * s, 0.17 * s, "#C8773A"))
        parts.append(svg_circle(px + 0.16 * s, py - 0.02 * s, 0.07 * s, "#FFF6E5"))
    elif has("beef", "steak", "mince") and not has("turkey"):
        parts.append(svg_box(px, py, 0.55 * s, 0.34 * s, "#8B3E2F"))
        parts.append(f'<line x1="{_f(px - 0.15 * s)}" y1="{_f(py + 0.05 * s)}" x2="{_f(px + 0.1 * s)}" '
                     f'y2="{_f(py - 0.05 * s)}" stroke="#F3D9C4" stroke-width="2"/>')
    elif has("turkey"):
        parts.append(svg_box(px, py, 0.55 * s, 0.34 * s, "#D08B4E"))
    elif has("pork"):
        parts.append(svg_box(px, py, 0.55 * s, 0.34 * s, "#E08E7A"))
    elif has("salmon", "cod", "tuna"):
        col = "#F4875B" if has("salmon") else ("#E9EEF2" if has("cod") else "#D9685A")
        parts.append(svg_ellipse(px, py, 0.32 * s, 0.16 * s, col))
        tail = (f"{_f(px + 0.3 * s)},{_f(py)} {_f(px + 0.48 * s)},{_f(py + 0.14 * s)} "
                f"{_f(px + 0.48 * s)},{_f(py - 0.14 * s)}")
        parts.append(f'<polygon points="{tail}" fill="{col}"/>')
        parts.append(svg_circle(px - 0.18 * s, py + 0.04 * s, 0.03 * s, "#2B2B2B"))
    elif has("egg"):
        for dx in (-0.2, 0.2):
            parts.append(svg_ellipse(px + dx * s, py, 0.2 * s, 0.16 * s, "#FFFFFF"))
            parts.append(svg_circle(px + dx * s, py, 0.08 * s, "#F5B82E"))
    elif has("tofu", "tempeh"):
        parts.append(svg_box(px, py, 0.4 * s, 0.4 * s, "#FFF4D6"))
    elif has("paneer", "halloumi", "feta", "ricotta", "mozzarella", "cottage"):
        parts.append(svg_box(px, py, 0.42 * s, 0.34 * s, "#FFF0B3"))
        parts.append(svg_circle(px - 0.1 * s, py + 0.04 * s, 0.03 * s, "#E8CF7A"))
    elif has("chickpea", "lentil", "bean", "edamame"):
        for i in range(7):
            parts.append(svg_circle(px + (i % 4 - 1.5) * 0.12 * s, py + (i // 4 - 0.5) * 0.12 * s,
                                    0.06 * s, "#D9A441"))
    elif has("yogurt"):
        parts.append(svg_ellipse(px, py, 0.38 * s, 0.2 * s, "#FFFFFF"))

    spots = [(-0.55, 0.42), (0.55, 0.45)]
    veg = []
    if has("tomato"):
        veg.append("tomato")
    if has("spinach", "kale", "greens", "cavolo", "rocket", "lettuce", "gem", "green beans",
           "asparagus", "broccoli", "cucumber", "mint", "parsley", "basil", "coriander", "dill", "pea"):
        veg.append("greens")
    if has("carrot", "squash", "pumpkin", "sweet potato", "parsnip"):
        veg.append("orange")
    if has("pepper"):
        veg.append("pepper")
    if has("berr"):
        veg.append("berries")
    if has("corn"):
        veg.append("corn")
    if has("mushroom"):
        veg.append("mushroom")
    if has("apple"):
        veg.append("apple")
    for kind, (dx, dy) in zip(veg[:2], spots):
        x, y = cx + dx * s, cy + dy * s
        if kind == "tomato":
            parts.append(svg_circle(x, y, 0.14 * s, "#E0463B"))
            parts.append(svg_leaf(x, y + 0.1 * s, 0.22 * s, "#2E8B57"))
        elif kind == "greens":
            parts.append(svg_leaf(x - 0.05 * s, y - 0.05 * s, 0.32 * s, "#3FA06A"))
            parts.append(svg_leaf(x + 0.1 * s, y - 0.02 * s, 0.26 * s, "#2E8B57"))
        elif kind == "orange":
            for k in range(3):
                parts.append(svg_circle(x + (k - 1) * 0.14 * s, y + (k % 2) * 0.06 * s, 0.09 * s, "#F28C28"))
        elif kind == "pepper":
            parts.append(svg_box(x, y, 0.3 * s, 0.24 * s, "#E53935"))
        elif kind == "berries":
            for k in range(4):
                parts.append(svg_circle(x + (k % 2 - 0.5) * 0.14 * s, y + (k // 2 - 0.5) * 0.14 * s, 0.07 * s,
                                        "#7E57C2" if k % 2 else "#D81B60"))
        elif kind == "corn":
            for k in range(3):
                parts.append(svg_circle(x + (k - 1) * 0.12 * s, y, 0.08 * s, "#F4C430"))
        elif kind == "mushroom":
            parts.append(svg_ellipse(x, y + 0.03 * s, 0.16 * s, 0.1 * s, "#D7B99A"))
            parts.append(svg_box(x, y - 0.07 * s, 0.07 * s, 0.1 * s, "#F5EBD9"))
        elif kind == "apple":
            parts.append(svg_circle(x, y, 0.14 * s, "#E53935"))
            parts.append(svg_leaf(x + 0.03 * s, y + 0.12 * s, 0.14 * s, "#2E8B57"))

    # face: eyes, cheeks and a smile sampled along an arc (avoids flip ambiguity)
    parts.append(svg_circle(cx - 0.36 * s, cy - 0.5 * s, 0.07 * s, "#2B2B2B"))
    parts.append(svg_circle(cx + 0.36 * s, cy - 0.5 * s, 0.07 * s, "#2B2B2B"))
    r = 0.28 * s
    ccx, ccy = cx, cy - 0.56 * s
    pts = []
    for i in range(15):
        ang = math.radians(200 + i * 140 / 14)
        pts.append(f"{_f(ccx + r * math.cos(ang))},{_f(ccy + r * math.sin(ang))}")
    parts.append(f'<polyline points="{" ".join(pts)}" fill="none" stroke="#2B2B2B" stroke-width="2.2" '
                 f'stroke-linecap="round"/>')
    parts.append(svg_circle(cx - 0.6 * s, cy - 0.6 * s, 0.09 * s, "#F8A5A5"))
    parts.append(svg_circle(cx + 0.6 * s, cy - 0.6 * s, 0.09 * s, "#F8A5A5"))

    return (f'<svg viewBox="0 0 200 170" role="img" aria-label="Cartoon bowl for {esc(recipe["name"])}">'
            f'<g transform="translate(100 118) scale(1 -1)">{"".join(parts)}</g></svg>')


def icon_svg(kind, col):
    if kind == "leaf":
        return (f'<svg viewBox="0 0 100 100" width="90" height="90" aria-hidden="true">'
                f'<path d="M20 90 C5 60 25 25 70 15 C95 40 85 80 20 90Z" fill="{col}"/>'
                f'<path d="M20 90 L62 28" stroke="#fff" stroke-width="4" fill="none"/></svg>')
    if kind == "carrot":
        return (f'<svg viewBox="0 0 100 100" width="90" height="90" aria-hidden="true">'
                f'<path d="M45 38 C35 22 38 12 48 6 C54 20 52 30 45 38Z" fill="#2E8B57"/>'
                f'<path d="M56 38 C66 22 62 12 52 6 C46 20 48 30 56 38Z" fill="#3FA06A"/>'
                f'<polygon points="28,38 72,38 50,96" fill="{col}"/>'
                f'<line x1="38" y1="56" x2="46" y2="60" stroke="#B85A14" stroke-width="3"/>'
                f'<line x1="50" y1="72" x2="56" y2="70" stroke="#B85A14" stroke-width="3"/></svg>')
    if kind == "steak":
        def pts(k):
            s = 45 * k
            cx, cy = 50, 50
            return (f"M{cx - 0.8 * s} {cy + 0.1 * s} C{cx - 0.95 * s} {cy - 0.5 * s} {cx - 0.4 * s} {cy - 0.75 * s} "
                    f"{cx} {cy - 0.6 * s} C{cx + 0.45 * s} {cy - 0.8 * s} {cx + 0.95 * s} {cy - 0.5 * s} "
                    f"{cx + 0.85 * s} {cy} C{cx + 0.95 * s} {cy + 0.5 * s} {cx + 0.4 * s} {cy + 0.7 * s} "
                    f"{cx} {cy + 0.55 * s} C{cx - 0.4 * s} {cy + 0.75 * s} {cx - 0.9 * s} {cy + 0.5 * s} "
                    f"{cx - 0.8 * s} {cy + 0.1 * s}Z")
        return (f'<svg viewBox="0 0 100 100" width="90" height="90" aria-hidden="true">'
                f'<path d="{pts(1.0)}" fill="#F7E3CF"/><path d="{pts(0.86)}" fill="{col}"/>'
                f'<g stroke="#F7E3CF" stroke-width="3" stroke-linecap="round">'
                f'<line x1="32" y1="42" x2="40" y2="50"/><line x1="48" y1="36" x2="64" y2="46"/>'
                f'<line x1="36" y1="64" x2="54" y2="58"/></g></svg>')
    return ""


def dumbbell_svg(col):
    return (f'<svg viewBox="0 0 120 60" width="120" height="60" aria-hidden="true">'
            f'<rect x="20" y="26" width="80" height="8" rx="3" fill="#fff"/>'
            f'<rect x="8" y="14" width="16" height="32" rx="5" fill="#fff"/>'
            f'<rect x="96" y="14" width="16" height="32" rx="5" fill="#fff"/>'
            f'<rect x="0" y="22" width="8" height="16" rx="3" fill="#fff"/>'
            f'<rect x="112" y="22" width="8" height="16" rx="3" fill="#fff"/></svg>')


# ---------- HTML building blocks ----------

def tick(id_, kind="done", label="", cross=False):
    cls = "tk cross" if cross else "tk"
    sym_label = f' <span class="sr">{esc(label)}</span>' if label else ""
    box = f'<span class="box" aria-hidden="true"></span>'
    return (f'<label class="{cls}" title="{esc(label)}"><input type="checkbox" data-id="{esc(id_)}" '
            f'data-kind="{kind}" aria-label="{esc(label or ("cross" if cross else "tick"))}">{box}{sym_label}</label>')


def field(id_, placeholder="", cls="field", kind=None):
    return f'<input class="{cls}" type="text" data-id="{esc(id_)}" placeholder="{esc(placeholder)}">'


def area(id_, placeholder=""):
    return f'<textarea class="field" data-id="{esc(id_)}" placeholder="{esc(placeholder)}"></textarea>'


def cover(ed, key):
    return f"""
<header class="hero" style="--main:{ed['main']};--tint:{ed['tint']}">
  <div class="logo-plate"><img src="{LOGO_SRC}" alt="Willness 2027"></div>
  <span class="badge">{esc(ed['title'])}</span>
  <div>{icon_svg(ed['icon'], '#fff')}</div>
  <p class="quote">Plan the training. Prep the plate. Track the wins.</p>
</header>"""


def stats_block():
    return """
<div class="stats" id="progress-top">
  <div class="stat"><b id="st-sessions">0 / 0</b><span>gym sessions ticked</span>
    <div class="bar"><i id="st-bar"></i></div></div>
  <div class="stat"><b id="st-preps">0</b><span>meals prepped</span></div>
  <div class="stat"><b id="st-habits">0 / 0</b><span>daily habits ticked</span></div>
</div>"""


def how_to():
    steps = [
        "Your edition: green = vegetarian, orange = vegan, red = meat lovers. Recipes match your diet.",
        "Tick ✓ when you've done something. Cross ✗ when you missed it. Both are honest and useful.",
        "Recipes are grouped by season. Repeat any recipe as often as you need.",
        "Each week shows two suggested recipes from the current season. Use them, swap them or ignore them.",
        "Your ticks and notes save in this browser. To print a blank copy, use Print, or choose Save as PDF.",
        "Macros are approximate per serving. Check them with a tracking app, and talk to a doctor or registered dietitian if you have a health condition.",
    ]
    items = "".join(f"<li>{esc(s)}</li>" for s in steps)
    return f"""
<section class="card" id="how">
  <h2>How to use this planner</h2>
  <ol style="padding-left:20px;font-size:1.05rem">{items}</ol>
  <div class="legend">
    {tick('demo-done', 'demo', '')} <span>Done</span>
    {tick('demo-missed', 'demo', '', cross=True)} <span>Missed or skipped</span>
  </div>
</section>"""


def profile():
    labels = ["Name", "Start date", "Height (cm)", "Starting weight (kg)", "Goal weight (kg)", "Target date",
              "Training days per week", "Equipment I have", "Allergies or dislikes"]
    fields = "".join(f'<div><label>{esc(l)}</label>{field("profile-" + str(i), l)}</div>'
                     for i, l in enumerate(labels))
    return f"""
<section class="card" id="profile">
  <h2>My profile and goals</h2>
  <div class="grid2">{fields}</div>
  <h4>My 'why'</h4>
  {area('profile-why', 'Write the reason you started. Read it on hard days.')}
</section>"""


def progress():
    rows = []
    for r in range(18):
        rows.append(f"<tr><td>{field(f'prog-{r}-date', 'DD/MM', 'field')}</td>"
                    f"<td>{field(f'prog-{r}-weight', 'kg', 'field')}</td>"
                    f"<td>{field(f'prog-{r}-waist', 'cm', 'field')}</td>"
                    f"<td>{field(f'prog-{r}-fat', '%', 'field')}</td>"
                    f"<td>{field(f'prog-{r}-notes', '', 'field')}</td></tr>")
    return f"""
<section class="card" id="progress">
  <h2>Progress tracker</h2>
  <p>Log once a week, or every two weeks if that feels better.</p>
  <table class="t"><thead><tr><th>Date</th><th>Weight</th><th>Waist</th><th>Body fat</th><th>Notes</th></tr></thead>
  <tbody>{''.join(rows)}</tbody></table>
</section>"""


def season_section(ed, key, season):
    colour, tint, _ = SEASONS[season]
    cards = []
    for i, r in enumerate(BROWSER_RECIPES[key][season]):
        rid = f"{key}-{season.lower()}-{i}"
        ing = "".join(f"<li>{esc(x)}</li>" for x in r["ing"])
        cards.append(f"""
<article class="recipe">
  <div class="rhead">{meal_svg(r, ed['main'])}
    <div>
      <h3>{esc(r['name'])}</h3>
      <div class="macros"><span><b>{r['kcal']}</b> kcal</span><span><b>{r['p']} g</b> protein</span>
        <span><b>{r['c']} g</b> carbs</span><span><b>{r['f']} g</b> fat</span></div>
    </div>
  </div>
  <ul class="ing">{ing}</ul>
  <div class="actions">
    <button class="cook-btn" type="button" data-cook="{rid}">How to cook</button>
    {tick(rid + '-tried', 'recipe', '')} Tried it
    {tick(rid + '-skip', 'recipe', '', cross=True)} Skip
    Rating <input class="field rating" type="number" min="1" max="10" data-id="{rid}-rating" placeholder="1–10">
  </div>
  <details class="more"><summary>Method and my adjustments</summary>
    <p>{esc(r['method'])}</p>
    {area(rid + '-notes', 'What I changed, or what I’ll try next time')}
  </details>
</article>""")
    return f"""
<section class="card" id="{season.lower()}">
  <div class="seasons-title"><h2>{season} meals</h2><span class="pill" style="background:{colour}">{season}</span></div>
  <p>Five recipes for this season. Repeat them as often as you like.</p>
  <div class="recipes">{''.join(cards)}</div>
</section>"""


def monthly_section(ed, m):
    name = MONTH_NAMES[m - 1]
    weeks = "".join(
        f'<tr><td>Week {w}</td><td class="c">{tick(f"m{m}-w{w}-kept", "kept", "Plan kept")}</td>'
        f'<td class="c">{tick(f"m{m}-w{w}-missed", "missed", "Plan missed", cross=True)}</td>'
        f'<td>{field(f"m{m}-w{w}-note", "")}</td></tr>'
        for w in range(1, 6))
    return f"""
<section class="card monthly" id="m{m}">
  <h2>{name} review</h2>
  <div class="quote-box">{esc(MONTH_QUOTES[m - 1])}</div>
  <h4>Wins this month</h4>{area(f'm{m}-wins')}
  <h4>What got in the way</h4>{area(f'm{m}-blockers')}
  <h4>Next month's focus</h4>{area(f'm{m}-focus')}
  <h4>Weeks</h4>
  <table class="t"><thead><tr><th>Week</th><th class="c">Kept</th><th class="c">Missed</th><th>Note</th></tr></thead>
  <tbody>{weeks}</tbody></table>
  <p>Overall rating for the month (1–10): {field(f'm{m}-rating', '')}</p>
</section>"""


def week_section(ed, key, n, mon):
    sun = mon + dt.timedelta(days=6)
    season = season_of(mon.month)
    colour, tint, _ = SEASONS[season]
    recs = RECIPES[key][season]
    picks = [recs[(n - 1) % 4]["name"], recs[(n + 1) % 4]["name"]]
    quote = WEEK_QUOTES[(n - 1) % len(WEEK_QUOTES)]

    gym_rows = []
    for d in range(7):
        day = mon + dt.timedelta(days=d)
        gym_rows.append(
            f"<tr><td><b>{day:%a} {day.day}</b></td>"
            f"<td>{field(f'w{n}-g{d}-work', 'Workout')}</td>"
            f"<td style='width:70px'>{field(f'w{n}-g{d}-min', 'min')}</td>"
            f"<td class='c'>{tick(f'w{n}-g{d}-done', 'done', 'Done')}</td>"
            f"<td class='c'>{tick(f'w{n}-g{d}-missed', 'missed', 'Missed', cross=True)}</td>"
            f"<td>{field(f'w{n}-g{d}-notes', 'Notes')}</td></tr>")

    days = "".join(f"<th class='c'>{x}</th>" for x in "MTWTFSS")
    habits = ["Water 2 L", "Sleep 7–8 hours", "Steps or 30 min walk", "Stretch or mobility"]
    hab_rows = []
    for h, hab in enumerate(habits):
        cells = "".join(
            f"<td class='c'>{tick(f'w{n}-h{h}-d{d}-yes', 'habit', '')}"
            f"{tick(f'w{n}-h{h}-d{d}-no', 'habitmiss', '', cross=True)}</td>"
            for d in range(7))
        hab_rows.append(f"<tr><td>{esc(hab)}</td>{cells}</tr>")

    meal_rows = []
    for d in range(7):
        day = mon + dt.timedelta(days=d)
        meal_rows.append(
            f"<tr><td><b>{day:%a} {day.day}</b></td>"
            f"<td>{field(f'w{n}-m{d}-b', 'Breakfast')}</td>"
            f"<td>{field(f'w{n}-m{d}-l', 'Lunch')}</td>"
            f"<td>{field(f'w{n}-m{d}-d', 'Dinner')}</td>"
            f"<td>{field(f'w{n}-m{d}-s', 'Snack')}</td>"
            f"<td class='c'>{tick(f'w{n}-m{d}-prep', 'prep', 'Prepped')}</td>"
            f"<td class='c'>{tick(f'w{n}-m{d}-skip', 'prepmiss', 'Skipped', cross=True)}</td></tr>")

    groc = "".join(
        f"<li class='gl'>{tick(f'w{n}-gr{i}-bought', 'grocery', 'Bought')}"
        f"{field(f'w{n}-gr{i}-item', 'Item')}</li>" for i in range(9))

    return f"""
<details class="week" id="w{n}" data-week="{n}">
  <summary><span>Week {n} of 52</span><span>{mon.day} {mon:%b} – {sun.day} {sun:%b %Y}</span>
    <span class="pill" style="background:{colour}">{season}</span></summary>
  <div class="wbody">
    <div class="quote-box">{esc(quote)}</div>
    <h4>Gym and activity</h4>
    <table class="t"><thead><tr><th>Day</th><th>Workout</th><th>Min</th><th class="c">✓</th><th class="c">✗</th><th>Notes</th></tr></thead>
    <tbody>{''.join(gym_rows)}</tbody></table>
    <h4>Daily habits <small style="font-weight:600;color:var(--soft)">✓ done · ✗ missed</small></h4>
    <table class="t habits"><thead><tr><th>Habit</th>{days}</tr></thead><tbody>{''.join(hab_rows)}</tbody></table>
    <p>This week's goal: {field(f'w{n}-goal', '')}</p>
    <p>Best moment: {field(f'w{n}-best', '')}</p>
    <p>What I'd change next week: {field(f'w{n}-change', '')}</p>
    <h4>Meal plan and prep</h4>
    <div class="sugg">Suggested this week: {esc(picks[0])} &nbsp;·&nbsp; {esc(picks[1])}</div>
    <table class="t"><thead><tr><th>Day</th><th>Breakfast</th><th>Lunch</th><th>Dinner</th><th>Snack</th>
      <th class="c">✓</th><th class="c">✗</th></tr></thead><tbody>{''.join(meal_rows)}</tbody></table>
    <h4>Grocery list</h4>
    <ul class="groc" style="list-style:none;padding:0;margin:0">{groc}</ul>
  </div>
</details>"""


def page(key, sync_url=None):
    ed = EDITIONS[key]
    main = ed["main"]
    seasons = "".join(season_section(ed, key, s) for s in SEASONS)
    months = "".join(monthly_section(ed, m) for m in range(1, 13))
    mondays = mondays_2027()
    weeks = "".join(week_section(ed, key, n, mon) for n, mon in enumerate(mondays, 1))
    options = "".join(f'<option value="{n}">Week {n}: {mon.day} {mon:%b}</option>'
                      for n, mon in enumerate(mondays, 1))
    nav = (f'<nav class="topnav noprint" style="--main:{main};--tint:{ed["tint"]}">'
           f'<img class="nav-logo" src="{LOGO_SRC}" alt="Willness"><a href="#how">Start</a><a href="#profile">Profile</a><a href="#progress">Progress</a>'
           f'<a href="#spring">Seasons</a><a href="#m1">Monthly</a><a href="#weeks">Weeks</a>'
           f'<label>Go to week <select id="week-jump"><option value="">choose</option>{options}</select></label>'
           f'<span class="spacer"></span>'
           f'<button id="print-btn" type="button">Print / Save PDF</button>'
           f'<button id="reset-btn" type="button">Reset my ticks</button></nav>')
    cook_data = {}
    for s_ in SEASONS:
        for i, r in enumerate(BROWSER_RECIPES[key][s_]):
            steps = [x.strip() for x in re.split(r'(?<=[.!?])\s+', r['method']) if x.strip()]
            cook_data[f"{key}-{s_.lower()}-{i}"] = {
                "name": r['name'],
                "summary": f"{r['kcal']} kcal · {r['p']} g protein · {r['c']} g carbs per serving",
                "ing": r['ing'],
                "steps": steps,
            }
    cook_json = json.dumps(cook_data, ensure_ascii=False).replace('</', '<\\/')
    cook_modal = ('<div id="cook-modal" class="cook-modal" hidden>'
                  '<div class="cook-dialog" role="dialog" aria-modal="true" aria-labelledby="cook-title">'
                  '<button class="cook-close" type="button" aria-label="Close">&times;</button>'
                  '<h2 id="cook-title"></h2><p class="cook-sub"></p>'
                  '<h3>Ingredients</h3><ul data-cook-ing></ul>'
                  '<h3>How to cook</h3><ol data-cook-steps></ol>'
                  '<div class="cook-foot"><button class="cook-done" type="button">Close</button></div>'
                  '</div></div>')
    css_vars = f":root{{--main:{main};--tint:{ed['tint']};--cur:{dumbbell_cursor(main)};}}\n"
    notes = ('<section class="card section-break"><h2>Notes</h2>'
             '<p class="pad-help">Write anything you want to remember. Saved automatically in this browser.</p>'
             '<textarea class="notepad" data-id="notes-pad" aria-label="Notes" '
             'placeholder="Start writing…"></textarea></section>'
             '<section class="card section-break"><h2>Ideas and reflections</h2>'
             '<p class="pad-help">Ideas, wins and things to change next time.</p>'
             '<textarea class="notepad" data-id="ideas-pad" aria-label="Ideas and reflections" '
             'placeholder="Start writing…"></textarea></section>')
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<link rel="icon" href="{LOGO_SRC}">
<title>Willness · Fit Planner 2027 · {esc(ed['title'])}</title>
<style>{css_vars}{CSS}{FX_CSS}{PREMIUM_CSS}{COOK_CSS}</style>
</head>
<body data-key="fit-planner-{key}" data-sync="{sync_url or ''}" style="--main:{main};--tint:{ed['tint']}">
{nav}
{cover(ed, key)}
<main>
  {stats_block()}
  {how_to()}
  {profile()}
  {progress()}
  <div class="section-break"></div>
  {seasons}
  <div id="monthly" class="section-break"></div>
  {months}
  <section id="weeks" class="section-break"><h2 style="color:var(--main)">52 weeks</h2>
    <p>Open a week to log workouts, habits, meals and groceries. Each week is one printed page or two.</p>
    <div class="weeks-list">{weeks}</div>
  </section>
  {notes}
  <p class="foot">Willness · Fit Planner 2027 · Macros are approximate. Consult a professional for health advice.</p>
</main>
<div class="print-foot">Willness · Fit Planner 2027 · {esc(ed['title'])}</div>
{cook_modal}
<script>window.COOK_DATA = {cook_json};</script>
<script>{JS}</script>
<script>{FX_JS}</script>
<script>{COOK_JS}</script>
</body>
</html>
"""


APP_DIR = os.path.join(HERE, "..", "fitness-app", "planners")


def build():
    os.makedirs(APP_DIR, exist_ok=True)
    for key, ed in EDITIONS.items():
        name = ed["file"].replace(".pdf", ".html")
        path = os.path.join(HERE, name)
        with open(path, "w", encoding="utf-8") as fh:
            fh.write(page(key))
        print("Wrote", path, f"{os.path.getsize(path) // 1024} KB")
        # Copy served by the member app: progress syncs with the account.
        app_path = os.path.join(APP_DIR, f"{key}.html")
        with open(app_path, "w", encoding="utf-8") as fh:
            fh.write(page(key, sync_url=f"/api/progress/{key}"))
        print("Wrote", app_path)


if __name__ == "__main__":
    build()
