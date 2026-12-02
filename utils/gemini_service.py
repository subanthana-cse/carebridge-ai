"""Gemini backend: PDF extraction, bilingual explanation and understanding questions."""
import json
import os
import re

import streamlit as st
from google import genai
from google.genai import types

MODEL = os.getenv("GEMINI_MODEL", "gemini-2.5-flash")


def get_api_key():
    key = os.getenv("GEMINI_API_KEY")
    if key:
        return key
    try:
        return st.secrets["GEMINI_API_KEY"]
    except Exception:
        return None


def has_api_key():
    return bool(get_api_key())


def _parse_json(text):
    text = re.sub(r"^```(?:json)?|```$", "", (text or "").strip(), flags=re.MULTILINE).strip()
    return json.loads(text)


def _call(contents):
    client = genai.Client(api_key=get_api_key())
    resp = client.models.generate_content(
        model=MODEL, contents=contents,
        config=types.GenerateContentConfig(response_mime_type="application/json", temperature=0.2))
    return _parse_json(resp.text)


EXTRACT_PROMPT = """You are reading a {kind} from a hospital. Extract ONLY what is written in the document.
Return JSON with exactly these keys:
{{"patient_name": "", "age": "", "diagnosis": "", "allergies": "", "instructions": "", "follow_up": "",
  "warning_signs": "",
  "medicines": [{{"name": "", "dose": "", "frequency": "", "duration": "", "route": ""}}]}}
Rules:
- If something is not written, use an empty string. Never guess or invent values.
- Keep medicine names as written. Put the strength (for example 500 mg) in "dose", not in "name".
- Keep frequency as written (for example BD, 1-0-1, twice daily).
- "instructions" is a short summary of diet, rest and other advice written in the document."""


def extract_document(pdf_bytes, kind):
    prompt = EXTRACT_PROMPT.format(kind=kind)
    data = _call([types.Part.from_bytes(data=pdf_bytes, mime_type="application/pdf"), prompt])
    data.setdefault("medicines", [])
    return data


EXPLAIN_PROMPT = """You help a patient understand their discharge paperwork. Using ONLY the data below, write a calm,
simple explanation a non-medical person can follow (about 150 words per language).
Cover: what the diagnosis is, which medicines are new, changed or no longer listed, and the missing information
the patient should ask about. Do NOT diagnose, do NOT tell the patient to start, stop or change any medicine, and
remind them to confirm every difference with their doctor or pharmacist.
Return JSON: {{"english": "...", "tamil": "..."}}. Write "tamil" in natural spoken-style Tamil script.

PREVIOUS PRESCRIPTION: {rx}
DISCHARGE SUMMARY: {dc}
REVIEW FLAGS (rule-based, not proof of error): {flags}
MISSING INFORMATION: {missing}"""


def generate_explanation(rx, dc, flags, missing):
    return _call(EXPLAIN_PROMPT.format(rx=json.dumps(rx), dc=json.dumps(dc),
                                       flags=json.dumps(flags), missing=json.dumps(missing)))


QUIZ_PROMPT = """Create {n} multiple-choice questions in {lang} that check whether a patient understood their discharge
summary (medicine names, when to take them, what to do about differences, when to return to hospital).
Use ONLY the data below. Each question has exactly 4 options and exactly one correct option.
Return JSON: [{{"question": "", "options": ["", "", "", ""], "answer_index": 0, "explanation": ""}}]

DISCHARGE SUMMARY: {dc}"""


def generate_questions(dc, language="English", n=4):
    return _call(QUIZ_PROMPT.format(n=n, lang=language, dc=json.dumps(dc)))
