"""Rule-based daily medicine timetable (Morning / Afternoon / Evening / Night) from written frequencies."""
import html
import re

from utils.discrepancy import norm_freq

SLOTS = ["Morning", "Afternoon", "Evening", "Night"]
ICONS = {"Morning": "🌅", "Afternoon": "☀️", "Evening": "🌆", "Night": "🌙"}


def esc(x):
    return html.escape(str(x))


def slots_for(freq):
    """Return (list of slots, special) where special is '', 'As needed' or 'Check frequency'."""
    raw = (freq or "").lower().strip()
    compact = re.sub(r"[\s.]", "", raw)
    m = re.fullmatch(r"([01])-([01])-([01])(?:-([01]))?", compact)
    if m:
        g = m.groups()
        if g[3] is None:
            picks = [("Morning", g[0]), ("Afternoon", g[1]), ("Night", g[2])]
        else:
            picks = list(zip(SLOTS, g))
        return [s for s, v in picks if v == "1"], ""
    if re.search(r"\b(night|bedtime|hs|nocte)\b", raw):
        return ["Night"], ""
    for word, slot in (("morning", "Morning"), ("afternoon", "Afternoon"), ("evening", "Evening")):
        if word in raw:
            return [slot], ""
    canon = norm_freq(freq)
    table = {"once daily": ["Morning"], "twice daily": ["Morning", "Night"],
             "three times daily": ["Morning", "Afternoon", "Night"], "four times daily": list(SLOTS)}
    if canon in table:
        return table[canon], ""
    if canon == "as needed":
        return [], "As needed"
    return [], "Check frequency"


def build_schedule(meds):
    by_slot = {s: [] for s in SLOTS}
    as_needed, unclear = [], []
    for med in meds:
        slots, special = slots_for(med.get("frequency", ""))
        for s in slots:
            by_slot[s].append(med)
        if special == "As needed":
            as_needed.append(med)
        elif special:
            unclear.append(med)
    return by_slot, as_needed, unclear


def _pill(m, tags):
    name = m.get("name", "")
    badge = tags.get(name.lower(), "")
    b = f'<span class="cb-badge {badge.lower()}">{esc(badge)}</span>' if badge else ""
    bits = [x for x in (m.get("dose"), ("for " + m["duration"]) if m.get("duration") else "", m.get("route")) if x]
    return f'<div class="cb-pill"><b>{esc(name)}</b>{b}<small>{esc(" · ".join(bits))}</small></div>'


def render_schedule_html(meds, tags=None, stopped=None):
    """HTML for the timetable. Lines are joined without newlines so Streamlit markdown keeps it as HTML."""
    tags = {k.lower(): v for k, v in (tags or {}).items()}
    by_slot, as_needed, unclear = build_schedule(meds)
    p = ["<style>.cb-sched{display:grid;grid-template-columns:repeat(auto-fit,minmax(210px,1fr));gap:14px;margin:.6rem 0}"
         ".cb-pill{border:1px solid #14513f;background:rgba(16,185,129,.12);border-radius:12px;padding:.5rem .7rem;margin:.45rem 0}"
         ".cb-pill small{color:#8bb7a6;display:block}"
         ".cb-badge{font-size:.7rem;font-weight:700;padding:.05rem .5rem;border-radius:999px;margin-left:.45rem;color:#02150f}"
         ".cb-badge.new{background:#fcd34d}.cb-badge.changed{background:#fda4af}</style>",
         '<div class="cb-sched">']
    for slot in SLOTS:
        p.append(f'<div class="cb-card"><b>{ICONS[slot]} {slot}</b>')
        if by_slot[slot]:
            p.extend(_pill(m, tags) for m in by_slot[slot])
        else:
            p.append('<div class="cb-pill"><small>Nothing at this time</small></div>')
        p.append("</div>")
    p.append("</div>")
    if as_needed:
        p.append('<div class="cb-card cb-sev-low"><b>🩹 Only when needed</b>' + "".join(_pill(m, tags) for m in as_needed) + "</div>")
    if unclear:
        p.append('<div class="cb-card cb-sev-medium"><b>❓ Timing not clear, ask your doctor</b>'
                 + "".join(_pill(m, tags) for m in unclear) + "</div>")
    if stopped:
        p.append('<div class="cb-card cb-sev-high"><b>⚠️ On the old prescription, not on the new list</b><br>'
                 + esc(", ".join(stopped)) + '<br><small>Ask your doctor whether this was stopped on purpose. '
                 'Do not stop or restart anything on your own.</small></div>')
    return "".join(p)