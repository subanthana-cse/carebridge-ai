"""Ask CareBridge: patient questions answered only from the uploaded documents."""
import json

from google.genai import types

from utils import gemini_service as gs

SYSTEM = """You are CareBridge, a helper that answers a patient's questions about their own discharge paperwork.
Use ONLY the documents below. Rules:
- If the answer is not written in the documents, say it is not written there and tell the patient to ask their doctor or pharmacist.
- Never diagnose. Never tell the patient to start, stop, skip or change a dose of any medicine.
- Medicine differences are review flags, not proof of an error. Say a doctor or pharmacist must confirm them.
- If the patient describes chest pain, trouble breathing, fainting, severe bleeding or similar, tell them to seek urgent medical care now.
- Reply in the same language as the question (Tamil in Tamil script, or English). Use simple words and keep it under 120 words.

DOCUMENTS (JSON):
{ctx}"""


def answer_question(history, rx, dc, flags, missing):
    ctx = json.dumps({"previous_prescription": rx, "discharge_summary": dc,
                      "review_flags": flags, "missing_information": missing}, ensure_ascii=False)
    contents = [types.Content(role="user" if m["role"] == "user" else "model",
                              parts=[types.Part(text=m["content"])]) for m in history[-10:]]
    client = gs.genai.Client(api_key=gs.get_api_key())
    resp = client.models.generate_content(
        model=gs.MODEL, contents=contents,
        config=types.GenerateContentConfig(system_instruction=SYSTEM.format(ctx=ctx), temperature=0.3))
    return resp.text


def demo_answer(question, dc, flags):
    """Simple keyword answers so the chat works in demo mode without a Gemini key."""
    q = question.lower()
    for m in dc.get("medicines", []):
        if m.get("name", "").lower() in q:
            bits = [x for x in (m.get("dose"), m.get("frequency"), m.get("duration"), m.get("route")) if x]
            return (f"{m['name']}: " + ", ".join(bits) + ". Please confirm with your doctor or pharmacist.")
    if any(w in q for w in ("change", "new", "differ", "மாற்ற", "புதிய")):
        if not flags:
            return "No differences were found between the two lists. A doctor should still confirm."
        lines = [f"- {f['medicine']}: {f['detail']}" for f in flags]
        return "These differences were flagged:\n" + "\n".join(lines) + "\n\nThey are review flags, not proof of errors. Please ask your doctor."
    if any(w in q for w in ("come back", "return", "follow", "hospital", "emergency", "warning")):
        fu = dc.get("follow_up") or "The follow-up date is not written, so please ask the hospital."
        ws = dc.get("warning_signs") or "Warning signs are not written, so please ask your doctor."
        return f"Follow-up: {fu}\n\nGo to the hospital if you notice: {ws}"
    return ("In demo mode I can answer about a medicine name, what changed, or when to come back. "
            "Add a Gemini key to ask anything in Tamil or English.")