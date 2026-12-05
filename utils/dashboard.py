"""Command-center look: navbar, hero, hologram heart, KPI cards and insights, all driven by the real review data."""
import html
import re

import streamlit as st
import streamlit.components.v1 as components

from utils.real_heart import LEVELS, real_heart_html
from utils.storage import load_reviews

CSS = """
<style>
.stApp{ background:
  radial-gradient(900px 500px at 85% -5%, rgba(16,185,129,.16), transparent 60%),
  radial-gradient(700px 400px at -5% 40%, rgba(34,211,238,.06), transparent 60%),
  linear-gradient(rgba(16,185,129,.035) 1px, transparent 1px) 0 0/52px 52px,
  linear-gradient(90deg, rgba(16,185,129,.035) 1px, transparent 1px) 0 0/52px 52px, #04120e; }
.cbd-nav{ display:flex; align-items:center; justify-content:space-between; gap:12px; flex-wrap:wrap; padding:.6rem 1.1rem;
  margin-bottom:1.6rem; border:1px solid #14513f; border-radius:999px; background:rgba(10,36,28,.7); backdrop-filter:blur(8px); }
.cbd-brand{ display:flex; align-items:center; gap:.6rem; font-weight:800; font-size:1.15rem; color:#e6fff5; }
.cbd-brand b{ color:#34d399; }
.cbd-chips{ display:flex; gap:.5rem; flex-wrap:wrap; }
.cbd-chip{ font-size:.78rem; padding:.28rem .8rem; border-radius:999px; border:1px solid #14513f; color:#8bb7a6; background:rgba(16,185,129,.08); }
.cbd-chip.live{ color:#6ee7b7; } .cbd-chip.live::before{ content:''; display:inline-block; width:7px; height:7px; border-radius:50%;
  background:#34d399; margin-right:.45rem; box-shadow:0 0 8px #34d399; animation:cbdBlink 1.6s infinite; }
@keyframes cbdBlink{ 50%{ opacity:.35; } }
.cbd-hero h1{ font-family:'DM Sans',sans-serif !important; font-weight:800; font-size:3.3rem; line-height:1.04; letter-spacing:-.03em;
  margin:.2rem 0 1rem; color:#fff; }
.cbd-hero h1 .hl{ background:linear-gradient(120deg,#34d399,#10b981 60%,#6ee7b7); -webkit-background-clip:text; background-clip:text; color:transparent; }
.cbd-hero p{ color:#a9cbbd; font-size:1.05rem; line-height:1.6; max-width:30rem; margin-bottom:1.2rem; }
.cbd-feats{ display:grid; grid-template-columns:repeat(4,1fr); gap:.8rem; margin:1.6rem 0 1rem; }
.cbd-feat{ text-align:center; font-size:.78rem; color:#a9cbbd; }
.cbd-feat span{ display:grid; place-items:center; width:46px; height:46px; margin:0 auto .45rem; font-size:1.3rem; border-radius:14px;
  border:1px solid #14513f; background:rgba(16,185,129,.1); box-shadow:0 0 18px rgba(16,185,129,.15); }
.cbd-feat b{ display:block; color:#e6fff5; font-size:.85rem; }
.cbd-badges{ display:flex; gap:.6rem; flex-wrap:wrap; }
.cbd-badge{ font-size:.75rem; color:#8bb7a6; border:1px solid #14513f; border-radius:10px; padding:.25rem .6rem; }
[class*="st-key-hero_reset"] button{ background:transparent !important; color:#e6fff5 !important; box-shadow:none !important;
  border:1px solid rgba(230,255,245,.45) !important; }
[class*="st-key-hero_reset"] button::after{ display:none; }

.st-key-cc{ transform:perspective(1800px) rotateY(-5deg) rotateX(2deg); transform-origin:left center; transition:transform .5s ease;
  padding:12px; border:1px solid #14513f; border-radius:26px; background:rgba(6,34,25,.55); box-shadow:0 30px 70px rgba(0,0,0,.5), 0 0 60px rgba(16,185,129,.1); }
.st-key-cc:hover{ transform:none; }
@media (max-width:900px){ .st-key-cc{ transform:none; } .cbd-hero h1{ font-size:2.4rem; } }

.cbd-card{ border:1px solid #14513f; border-radius:18px; padding:.9rem 1rem; margin-bottom:.7rem;
  background:linear-gradient(160deg,rgba(20,81,63,.36),rgba(8,30,23,.85)); box-shadow:0 10px 26px rgba(0,0,0,.3); }
.cbd-title{ font-size:.74rem; letter-spacing:.06em; text-transform:uppercase; color:#8bb7a6; margin-bottom:.45rem; display:flex; justify-content:space-between; }
.cbd-big{ font-size:2.1rem; font-weight:800; line-height:1.1; background:linear-gradient(120deg,#e6fff5,#6ee7b7); -webkit-background-clip:text; background-clip:text; color:transparent; }
.cbd-big.warn{ background:linear-gradient(120deg,#fde7b0,#f59e0b); -webkit-background-clip:text; background-clip:text; }
.cbd-sub{ color:#8bb7a6; font-size:.8rem; } .cbd-name{ font-weight:700; color:#e6fff5; }
.cbd-dx{ margin-top:.4rem; font-size:.8rem; color:#a9cbbd; }
.cbd-li{ display:flex; align-items:center; gap:.5rem; font-size:.82rem; color:#e6fff5; padding:.22rem 0; border-top:1px solid rgba(20,81,63,.6); }
.cbd-li small{ margin-left:auto; color:#8bb7a6; }
.dot{ width:9px; height:9px; border-radius:50%; flex:none; } .dot.high{ background:#fb7185; box-shadow:0 0 8px #fb7185; }
.dot.medium{ background:#f59e0b; } .dot.low{ background:#6ee7b7; }
.cbd-kpis{ display:grid; grid-template-columns:1fr 1fr; gap:.6rem; }
.cbd-kpi .cbd-big{ font-size:1.6rem; }
.cbd-ai{ font-size:.83rem; color:#cfe9de; line-height:1.5; }
.cbd-bar{ margin:.45rem 0; font-size:.78rem; color:#a9cbbd; }
.cbd-bar div{ height:8px; border-radius:6px; background:rgba(20,81,63,.6); margin-top:.2rem; overflow:hidden; }
.cbd-bar i{ display:block; height:100%; border-radius:6px; background:linear-gradient(90deg,#059669,#34d399); }
.cbd-bar i.high{ background:linear-gradient(90deg,#e11d48,#fb7185); } .cbd-bar i.medium{ background:linear-gradient(90deg,#d97706,#fbbf24); }
.cbd-donut{ width:118px; height:118px; margin:.2rem auto; border-radius:50%; display:grid; place-items:center; font-weight:800; font-size:1.3rem; color:#e6fff5; }
.cbd-ops{ display:grid; grid-template-columns:repeat(6,1fr); gap:.7rem; }
.cbd-op{ border:1px solid #14513f; border-radius:16px; padding:.8rem 1rem; background:rgba(10,36,28,.7); }
.cbd-op b{ display:block; font-size:1.5rem; color:#e6fff5; } .cbd-op span{ font-size:.74rem; color:#8bb7a6; }
@media (max-width:900px){ .cbd-ops{ grid-template-columns:repeat(2,1fr); } .cbd-feats{ grid-template-columns:repeat(2,1fr); } }
</style>
"""

TYPE_LABEL = {"DOSE_CHANGED": "Dose changed", "FREQUENCY_CHANGED": "Frequency changed", "ROUTE_CHANGED": "Route changed",
              "DURATION_CHANGED": "Duration changed", "NOT_CONTINUED": "Not continued", "NEW_MEDICINE": "New medicine",
              "DUPLICATE_ENTRY": "Duplicate entry"}


def inject_dashboard_css():
    st.markdown(CSS, unsafe_allow_html=True)


def _e(x):
    return html.escape(str(x))


def _cut(text, n):
    text = " ".join(str(text).split())
    return text if len(text) <= n else text[: n - 1] + "…"


def navbar_html(demo_mode, model):
    status = '<span class="cbd-chip">Demo mode</span>' if demo_mode else f'<span class="cbd-chip live">Gemini · {_e(model)}</span>'
    logo = ('<svg width="30" height="28" viewBox="0 0 32 29"><path d="M16 28C16 28 1 18 1 9C1 4 5 1 9 1C12 1 15 3 16 6C17 3 20 1 23 1C27 1 31 4 31 9C31 18 16 28 16 28Z" '
            'fill="none" stroke="#34d399" stroke-width="2.2"/><path d="M4 14h6l2-4 3 8 2-5 2 1h9" fill="none" stroke="#34d399" stroke-width="1.6"/></svg>')
    return (f'<div class="cbd-nav"><div class="cbd-brand">{logo}CareBridge <b>AI</b></div><div class="cbd-chips">'
            f'{status}<span class="cbd-chip">Tamil + English</span><span class="cbd-chip">Prototype · professional must verify</span></div></div>')


def hero_top_html():
    return ('<div class="cbd-hero"><h1>Safer discharge.<br>Clearer <span class="hl">care.</span></h1>'
            '<p>Compare a previous prescription with the discharge summary, flag what changed or is missing, '
            'and explain it to the patient in Tamil and English.</p></div>')


def hero_features_html():
    feats = [("📄", "AI extraction", "Reads PDFs"), ("⚠️", "Review flags", "Rule-based"), ("🗣️", "Tamil voice", "Explain and ask"), ("🔔", "Reminders", "Timetable")]
    cells = "".join(f'<div class="cbd-feat"><span>{i}</span><b>{t}</b>{s}</div>' for i, t, s in feats)
    badges = "".join(f'<span class="cbd-badge">{b}</span>' for b in ("Review flags, not diagnoses", "Human verifies", "Not clinically validated"))
    return f'<div class="cbd-hero"><div class="cbd-feats">{cells}</div><div class="cbd-badges">{badges}</div></div>'


def _card(title, body, right=""):
    return f'<div class="cbd-card"><div class="cbd-title"><span>{title}</span><span>{right}</span></div>{body}</div>'


def overview_card(data):
    if not data:
        return _card("Patient overview", '<div class="cbd-big">—</div><div class="cbd-sub">Load documents to begin</div>')
    rx, dc = data["rx"], data["dc"]
    name = dc.get("patient_name") or rx.get("patient_name") or "Patient"
    age = dc.get("age") or rx.get("age")
    body = (f'<div class="cbd-name">{_e(name)}</div><div class="cbd-sub">{"Age " + _e(age) if age else "Age not written"}</div>'
            f'<div class="cbd-big">{len(dc["medicines"])}</div><div class="cbd-sub">medicines at discharge</div>'
            f'<div class="cbd-dx">{_e(_cut(dc.get("diagnosis") or "Diagnosis not written", 70))}</div>')
    return _card("Patient overview", body)


def alerts_card(data):
    high = [f for f in data["flags"] if f["severity"] == "High"] if data else []
    if not data:
        return _card("Critical alerts", '<div class="cbd-big">—</div><div class="cbd-sub">Nothing loaded yet</div>')
    items = "".join(f'<div class="cbd-li"><i class="dot high"></i>{_e(f["medicine"])}<small>{TYPE_LABEL.get(f["type"], f["type"])}</small></div>' for f in high[:3])
    body = f'<div class="cbd-big warn">{len(high)}</div><div class="cbd-sub">{"need immediate review" if high else "no high-attention flags"}</div>{items}'
    return _card("Critical alerts", body, "⚠️" if high else "✅")


def kpi_card(data):
    flags = data["flags"] if data else []
    vals = [("Review flags", len(flags) if data else "—"), ("High attention", sum(f["severity"] == "High" for f in flags) if data else "—"),
            ("Missing info", len(data["missing"]) if data else "—"),
            ("Medicines", f'{len(data["rx"]["medicines"])}→{len(data["dc"]["medicines"])}' if data else "—")]
    cells = "".join(f'<div class="cbd-kpi"><div class="cbd-big">{v}</div><div class="cbd-sub">{l}</div></div>' for l, v in vals)
    return _card("Review summary", f'<div class="cbd-kpis">{cells}</div>')


def assistant_card(state, data):
    chat = [m for m in state.get("chat", []) if m["role"] == "assistant"]
    exp = state.get("explanation")
    if chat:
        text = chat[-1]["content"]
    elif exp:
        text = exp.get("english", "")
    elif data:
        text = "Open Patient explanation to generate a Tamil and English summary, or ask a question by voice."
    else:
        text = "Load the demo data or upload two PDFs. I will compare them and explain the differences."
    return _card("AI assistant", f'<div class="cbd-ai">{_e(_cut(text, 230))}</div>', "● CareBridge")


def bars_card(data):
    counts = {}
    for f in (data["flags"] if data else []):
        counts.setdefault(f["type"], [0, f["severity"].lower()])[0] += 1
    if not counts:
        return _card("Flags by type", '<div class="cbd-sub">No flags to show yet.</div>')
    top = max(c for c, _ in counts.values())
    rows = "".join(f'<div class="cbd-bar">{TYPE_LABEL.get(t, t)} · {c}<div><i class="{sev}" style="width:{100 * c // top}%"></i></div></div>' for t, (c, sev) in counts.items())
    return _card("Flags by type", rows)


def queue_card(data):
    flags = data["flags"][:5] if data else []
    if not flags:
        return _card("Review queue", '<div class="cbd-sub">Nothing waiting for review.</div>')
    rows = "".join(f'<div class="cbd-li"><i class="dot {f["severity"].lower()}"></i>{_e(_cut(f["medicine"], 26))}<small>{TYPE_LABEL.get(f["type"], f["type"])}</small></div>' for f in flags)
    return _card("Review queue", rows, f'{len(data["flags"])} total')


def donut_card(state):
    m = re.match(r"(\d+)/(\d+)", state.get("quiz_score", "") or "")
    pct = round(100 * int(m.group(1)) / max(1, int(m.group(2)))) if m else 0
    bg = (f"radial-gradient(closest-side,#0a241c 72%,transparent 73% 100%),conic-gradient(#34d399 0 {pct}%,rgba(20,81,63,.6) {pct}% 100%)")
    inner = f"{pct}%" if m else "—"
    return _card("Understanding score", f'<div class="cbd-donut" style="background:{bg}">{inner}</div><div class="cbd-sub" style="text-align:center">Patient quiz result</div>')


def ops_strip(data):
    df = load_reviews()
    verified = int((df["status"] == "Verified by healthcare professional").sum()) if not df.empty else 0
    vals = [("Previous Rx medicines", len(data["rx"]["medicines"]) if data else "—"), ("Discharge medicines", len(data["dc"]["medicines"]) if data else "—"),
            ("Review flags", len(data["flags"]) if data else "—"), ("Missing items", len(data["missing"]) if data else "—"),
            ("Reviews saved", len(df)), ("Verified by professional", verified)]
    return '<div class="cbd-ops">' + "".join(f'<div class="cbd-op"><b>{v}</b><span>{l}</span></div>' for l, v in vals) + "</div>"


HOLO_CSS = """
canvas{position:relative;z-index:2} #bpm{z-index:3;top:14px;bottom:auto}
.beam{position:absolute;left:50%;bottom:34px;width:44%;height:72%;transform:translateX(-50%);z-index:1;pointer-events:none;
  background:linear-gradient(to top,__AURA__55,transparent);clip-path:polygon(16% 100%,84% 100%,100% 0,0 0);opacity:.55}
.plat{position:absolute;left:50%;bottom:6px;width:80%;height:78px;transform:translateX(-50%);z-index:1;pointer-events:none}
.plat i{position:absolute;left:50%;top:50%;transform:translate(-50%,-50%);border-radius:50%;border:2px solid __AURA__;
  box-shadow:0 0 16px __AURA__,inset 0 0 16px __AURA__66;animation:ringglow 2.4s ease-in-out infinite}
.plat i:nth-child(1){width:100%;height:60px;opacity:.55} .plat i:nth-child(2){width:72%;height:44px;opacity:.8;animation-delay:.3s}
.plat i:nth-child(3){width:44%;height:26px;background:radial-gradient(ellipse,__AURA__99,transparent 70%);animation-delay:.6s}
@keyframes ringglow{50%{filter:brightness(1.5)}}
@media (prefers-reduced-motion:reduce){.plat i{animation:none}}
"""


def hologram_html(level="calm"):
    """The 3D heart standing on a glowing hologram platform."""
    aura = LEVELS.get(level, LEVELS["calm"])["aura"]
    h = real_heart_html(level)
    old = '<div id="wrap"><canvas id="c"></canvas>'
    assert old in h
    h = h.replace(old, '<div id="wrap"><div class="beam"></div><div class="plat"><i></i><i></i><i></i></div><canvas id="c"></canvas>', 1)
    return h.replace("</style>", HOLO_CSS.replace("__AURA__", aura) + "</style>", 1)


def render_command_center(slot, level, msg, data, state):
    with slot.container(key="cc"):
        a, b, c = st.columns([1, 1.2, 1])
        a.markdown(overview_card(data) + alerts_card(data), unsafe_allow_html=True)
        with b:
            components.html(hologram_html(level), height=430)
            st.caption(msg)
        c.markdown(kpi_card(data) + assistant_card(state, data), unsafe_allow_html=True)


def render_insights(slot, data, state):
    with slot.container():
        a, b, c = st.columns([1.2, 1.2, 0.9])
        a.markdown(bars_card(data), unsafe_allow_html=True)
        b.markdown(queue_card(data), unsafe_allow_html=True)
        c.markdown(donut_card(state), unsafe_allow_html=True)
        st.markdown(ops_strip(data), unsafe_allow_html=True)