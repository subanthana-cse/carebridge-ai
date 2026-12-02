"""Rule-based comparison of two medicine lists.
Every result is a REVIEW FLAG, not proof of an error. A healthcare professional must verify it."""
import re
import difflib

FORMS = r"\b(tab|tabs|tablet|tablets|cap|caps|capsule|capsules|syp|syrup|inj|injection|susp|suspension|drops|oint|ointment|cream|gel)\b\.?"

FREQ = {
    "once daily": ["oncedaily", "onceaday", "daily", "od", "qd", "1-0-0", "0-1-0", "0-0-1",
                   "atnight", "atbedtime", "bedtime", "hs", "nocte", "nightly", "1/day"],
    "twice daily": ["twicedaily", "twiceaday", "bd", "bid", "1-0-1", "2/day", "2times/day"],
    "three times daily": ["thricedaily", "threetimesdaily", "tds", "tid", "1-1-1", "3/day", "3times/day"],
    "four times daily": ["fourtimesdaily", "qid", "1-1-1-1", "4/day", "4times/day"],
    "as needed": ["sos", "prn", "asneeded", "ifneeded", "whenrequired"],
}
ROUTES = {"oral": ["oral", "po", "bymouth", "orally"], "iv": ["iv", "intravenous"],
          "im": ["im", "intramuscular"], "sc": ["sc", "subcutaneous", "subcut"], "topical": ["topical", "external"]}

SEVERITY = {"DOSE_CHANGED": "High", "FREQUENCY_CHANGED": "High", "ROUTE_CHANGED": "High",
            "NOT_CONTINUED": "High", "NEW_MEDICINE": "Medium", "DURATION_CHANGED": "Low",
            "DUPLICATE_ENTRY": "Medium"}


def base_name(name):
    n = (name or "").lower()
    n = re.sub(FORMS, " ", n)
    n = re.sub(r"\d+(\.\d+)?\s*(mg|mcg|g|ml|iu|%)", " ", n)
    n = re.sub(r"[^a-z\s]", " ", n)
    return " ".join(n.split())


def norm_dose(d):
    return re.sub(r"\s+", "", (d or "").lower())


def norm_freq(f):
    s = re.sub(r"[.\s]", "", (f or "").lower())
    for canon, keys in FREQ.items():
        if s in keys:
            return canon
    return s


def norm_route(r):
    s = re.sub(r"[.\s]", "", (r or "").lower())
    for canon, keys in ROUTES.items():
        if s in keys:
            return canon
    return s


def duration_days(d):
    s = (d or "").lower().strip()
    m = re.match(r"^(\d+(?:\.\d+)?)\s*(day|days|d|week|weeks|wk|wks|month|months|mo)\b", s)
    if not m:
        return re.sub(r"\s+", "", s)
    n, unit = float(m.group(1)), m.group(2)
    if unit.startswith(("week", "wk")):
        return n * 7
    if unit.startswith(("month", "mo")):
        return n * 30
    return n


def _flag(kind, medicine, detail, before="", after=""):
    return {"type": kind, "severity": SEVERITY[kind], "medicine": medicine,
            "detail": detail, "previous": before, "discharge": after}


def compare_medicines(rx_meds, dc_meds):
    flags, used = [], set()
    for rx in rx_meds:
        rn = base_name(rx.get("name", ""))
        best, best_score = None, 0.0
        for i, dc in enumerate(dc_meds):
            if i in used:
                continue
            score = difflib.SequenceMatcher(None, rn, base_name(dc.get("name", ""))).ratio()
            if score > best_score:
                best, best_score = i, score
        if best is None or best_score < 0.85:
            flags.append(_flag("NOT_CONTINUED", rx.get("name", ""),
                               "Listed in the previous prescription but not in the discharge summary. "
                               "It may be an intentional stop, so ask the prescriber to confirm."))
            continue
        used.add(best)
        dc = dc_meds[best]
        name = dc.get("name") or rx.get("name")
        pairs = [
            ("DOSE_CHANGED", "dose", norm_dose, "Dose differs"),
            ("FREQUENCY_CHANGED", "frequency", norm_freq, "Frequency differs"),
            ("DURATION_CHANGED", "duration", duration_days, "Duration differs"),
            ("ROUTE_CHANGED", "route", norm_route, "Route differs"),
        ]
        for kind, field, fn, label in pairs:
            a, b = rx.get(field, ""), dc.get(field, "")
            if a and b and fn(a) != fn(b):
                flags.append(_flag(kind, name, f"{label}: {a} to {b}. Could be intentional; please confirm.", a, b))
    for i, dc in enumerate(dc_meds):
        if i not in used:
            flags.append(_flag("NEW_MEDICINE", dc.get("name", ""),
                               "Appears in the discharge summary but not in the previous prescription."))
    seen = {}
    for dc in dc_meds:
        seen.setdefault(base_name(dc.get("name", "")), []).append(dc.get("name", ""))
    for names in seen.values():
        if len(names) > 1:
            flags.append(_flag("DUPLICATE_ENTRY", " / ".join(names),
                               "The same medicine seems to be listed more than once in the discharge summary."))
    order = {"High": 0, "Medium": 1, "Low": 2}
    return sorted(flags, key=lambda f: order[f["severity"]])


def check_missing_info(rx, dc):
    """Return a list of {document, item, detail} for blank but important fields."""
    out = []
    for label, doc in (("Previous prescription", rx), ("Discharge summary", dc)):
        for m in doc.get("medicines", []):
            for field in ("dose", "frequency", "duration"):
                if not str(m.get(field, "")).strip():
                    out.append({"document": label, "item": m.get("name", "Medicine"),
                                "detail": f"{field} is not written"})
    checks = [("diagnosis", "Diagnosis is missing"), ("allergies", "Allergy status is not documented"),
              ("follow_up", "Follow-up date or plan is missing"),
              ("warning_signs", "Warning signs to return for are not listed")]
    for field, msg in checks:
        if not str(dc.get(field, "")).strip():
            out.append({"document": "Discharge summary", "item": field.replace("_", " ").title(), "detail": msg})
    if not dc.get("medicines"):
        out.append({"document": "Discharge summary", "item": "Medicines", "detail": "No medicines were found"})
    return out
