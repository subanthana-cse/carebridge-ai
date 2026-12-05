"""CareBridge AI 2.0: 3D healthcare dashboard (Streamlit frontend + Gemini backend).
Hackathon prototype. Not a clinically validated medical system."""
import copy
import datetime
import html

import pandas as pd
import streamlit as st
import streamlit.components.v1 as components
from dotenv import load_dotenv

load_dotenv()

from utils import gemini_service as gs
from utils.demo_data import DEMO_DISCHARGE, DEMO_EXPLANATION, DEMO_PRESCRIPTION, DEMO_QUESTIONS
from utils.discrepancy import check_missing_info, compare_medicines
from utils.storage import load_reviews, save_review
from utils.theme import ecg_svg, heart_3d_html, inject_css
from utils.polish import inject_polish
from utils.real_heart import real_heart_html
from utils.dashboard import (hero_features_html, hero_top_html, inject_dashboard_css, navbar_html,
                             render_command_center, render_insights)
from utils.voice import tts_mp3, voice_player_html
from utils.chatbot import answer_question, demo_answer
from utils.mic import mic_question, speak_button_html
from utils.timetable import SLOTS, build_schedule, render_schedule_html
from utils.reminders import make_ics, reminder_player_html
st.set_page_config(page_title="CareBridge AI 2.0", page_icon="🫀", layout="wide")
inject_css()
inject_polish()
inject_dashboard_css()

MED_COLS = ["name", "dose", "frequency", "duration", "route"]
FIELDS = [("patient_name", "Patient name"), ("age", "Age"), ("diagnosis", "Diagnosis"),
          ("allergies", "Allergies"), ("follow_up", "Follow-up"), ("warning_signs", "Warning signs"),
          ("instructions", "Instructions")]

for key, default in {"prescription": None, "discharge": None, "ver": 0, "rx_meds_out": None,
                     "dc_meds_out": None, "explanation": None, "questions": {}, "quiz_score": ""}.items():
    st.session_state.setdefault(key, default)


# ---------- helpers ----------
def final_doc(prefix, raw):
    """Raw extracted doc merged with the user's manual corrections."""
    doc = copy.deepcopy(raw)
    for field, _ in FIELDS:
        doc[field] = st.session_state.get(f"{prefix}_{field}_{st.session_state.ver}", doc.get(field, ""))
    meds = st.session_state.get(f"{prefix}_meds_out")
    if meds is not None:
        doc["medicines"] = meds
    return doc


def load_docs(rx, dc):
    st.session_state.prescription, st.session_state.discharge = rx, dc
    st.session_state.ver += 1
    st.session_state.rx_meds_out = st.session_state.dc_meds_out = None
    st.session_state.explanation = None
    st.session_state.questions = {}
    st.session_state.quiz_score = ""


def doc_editor(prefix, title, raw):
    st.markdown(f"#### {title}")
    ver = st.session_state.ver
    df = pd.DataFrame(raw.get("medicines", []), columns=MED_COLS).fillna("").astype(str)
    edited = st.data_editor(df, num_rows="dynamic", hide_index=True, key=f"{prefix}_ed_{ver}")
    meds = edited.fillna("").astype(str).to_dict("records")
    st.session_state[f"{prefix}_meds_out"] = [m for m in meds if m["name"].strip()]
    with st.expander("Check or correct the other fields"):
        for field, label in FIELDS:
            st.text_input(label, value=str(raw.get(field, "")), key=f"{prefix}_{field}_{ver}")


def esc(x):
    return html.escape(str(x))


def need_docs():
    if not (st.session_state.prescription and st.session_state.discharge):
        st.info("Upload and extract both documents first (or load the demo data) on the Upload documents tab.")
        return True
    return False


def risk_level():
    """Decide how the hero heart should look from the current review result."""
    if not (st.session_state.prescription and st.session_state.discharge):
        return "calm", "Load documents and the heart will react to what it finds."
    rx = final_doc("rx", st.session_state.prescription)
    dc = final_doc("dc", st.session_state.discharge)
    flags = compare_medicines(rx["medicines"], dc["medicines"])
    missing = check_missing_info(rx, dc)
    high = sum(f["severity"] == "High" for f in flags)
    if high:
        return "alert", f"{high} high-attention flag(s) found, so the heart beats fast."
    if flags or missing:
        return "watch", "Some differences or missing items need a look."
    return "calm", "No differences found. The heart is steady."

# ---------- sidebar ----------
with st.sidebar:
    st.markdown("### CareBridge AI 2.0")
    reviewer = st.text_input("Reviewer name", placeholder="Your name")
    demo_default = not gs.has_api_key()
    demo_mode = st.toggle("Demo mode (no Gemini calls)", value=demo_default)
    if gs.has_api_key():
        st.success(f"Gemini key found. Model: {gs.MODEL}")
    else:
        st.warning("No GEMINI_API_KEY found. Running in demo mode. Add it to .env for real PDFs.")
    st.caption("Prototype for a hackathon. Not clinically validated.")

# ---------- hero ----------
st.markdown(navbar_html(demo_mode, gs.MODEL), unsafe_allow_html=True)
left, right = st.columns([1, 1.75])
with left:
    st.markdown(hero_top_html(), unsafe_allow_html=True)
    b1, b2, _ = st.columns([1.2, 1, 0.8])
    if b1.button("Try the demo", type="primary", key="hero_demo"):
        load_docs(DEMO_PRESCRIPTION, DEMO_DISCHARGE)
    if b2.button("Reset", key="hero_reset"):
        load_docs(None, None)
    st.markdown(hero_features_html(), unsafe_allow_html=True)
cc_slot = right.empty()
insights_slot = st.empty()
tab_up, tab_rev, tab_sched, tab_exp, tab_quiz, tab_hist = st.tabs(
    ["Upload documents", "Review differences", "Medicine timetable", "Patient explanation",
     "Understanding check", "History"])

# ---------- tab 1: upload ----------
with tab_up:
    c1, c2 = st.columns(2)
    rx_file = c1.file_uploader("Previous prescription (PDF)", type=["pdf"], key="rx_pdf")
    dc_file = c2.file_uploader("Discharge summary (PDF)", type=["pdf"], key="dc_pdf")
    b1, b2, _ = st.columns([1, 1, 2])
    if b1.button("Extract medicine details", type="primary"):
        if demo_mode:
            load_docs(DEMO_PRESCRIPTION, DEMO_DISCHARGE)
            st.success("Demo data loaded.")
        elif not (rx_file and dc_file):
            st.error("Please upload both PDFs, or turn on demo mode.")
        else:
            try:
                with st.spinner("Gemini is reading both documents..."):
                    rx = gs.extract_document(rx_file.getvalue(), "previous prescription")
                    dc = gs.extract_document(dc_file.getvalue(), "discharge summary")
                load_docs(rx, dc)
                st.success("Extraction done. Check the tables below, because AI can misread handwriting or scans.")
            except Exception as e:
                st.error(f"Extraction failed: {e}")
    if b2.button("Load demo data"):
        load_docs(DEMO_PRESCRIPTION, DEMO_DISCHARGE)
        st.success("Synthetic demo data loaded.")
    if st.session_state.prescription and st.session_state.discharge:
        st.caption("You can edit any cell. Every other tab uses your corrected version.")
        e1, e2 = st.columns(2)
        with e1:
            doc_editor("rx", "Previous prescription", st.session_state.prescription)
        with e2:
            doc_editor("dc", "Discharge summary", st.session_state.discharge)

# ---------- tab 2: review ----------
with tab_rev:
    if not need_docs():
        rx = final_doc("rx", st.session_state.prescription)
        dc = final_doc("dc", st.session_state.discharge)
        flags = compare_medicines(rx["medicines"], dc["medicines"])
        missing = check_missing_info(rx, dc)
        m1, m2, m3 = st.columns(3)
        m1.metric("Review flags", len(flags))
        m2.metric("High attention", sum(f["severity"] == "High" for f in flags))
        m3.metric("Missing information", len(missing))

        st.markdown("### Medicine differences")
        if not flags:
            st.success("No differences found by the rules. A professional should still verify the lists.")
        for f in flags:
            st.markdown(
                f'<div class="cb-card cb-sev-{f["severity"].lower()}"><span class="cb-tag">{esc(f["severity"])}</span>'
                f'<span class="cb-tag">{esc(f["type"].replace("_", " ").title())}</span>'
                f'<b>{esc(f["medicine"])}</b><br>{esc(f["detail"])}</div>', unsafe_allow_html=True)

        st.markdown("### Missing information")
        if not missing:
            st.success("Nothing important looks blank.")
        for m in missing:
            st.markdown(
                f'<div class="cb-card cb-sev-medium"><span class="cb-tag">{esc(m["document"])}</span>'
                f'<b>{esc(m["item"])}</b>: {esc(m["detail"])}</div>', unsafe_allow_html=True)

        st.markdown("### Professional review")
        status = st.selectbox("Status", ["Pending review", "Verified by healthcare professional",
                                         "Needs clarification from prescriber"])
        notes = st.text_area("Notes", placeholder="For example: Pantoprazole stop confirmed with Dr. ...")
        if st.button("Save review to history", type="primary"):
            save_review({
                "timestamp": datetime.datetime.now().isoformat(timespec="seconds"),
                "reviewer": reviewer, "patient_name": dc.get("patient_name") or rx.get("patient_name"),
                "diagnosis": dc.get("diagnosis"), "prescription_medicines": len(rx["medicines"]),
                "discharge_medicines": len(dc["medicines"]), "flags_total": len(flags),
                "flags_high": sum(f["severity"] == "High" for f in flags), "missing_items": len(missing),
                "flags_summary": "; ".join(f'{f["type"]}: {f["medicine"]}' for f in flags),
                "missing_summary": "; ".join(f'{m["item"]} ({m["detail"]})' for m in missing),
                "status": status, "notes": notes, "understanding_score": st.session_state.quiz_score})
            st.success("Review saved. See the History tab.")

# ---------- tab 3: explanation ----------
with tab_exp:
    if not need_docs():
        rx = final_doc("rx", st.session_state.prescription)
        dc = final_doc("dc", st.session_state.discharge)
        flags = compare_medicines(rx["medicines"], dc["medicines"])
        missing = check_missing_info(rx, dc)
        if st.button("Generate Tamil and English explanation", type="primary"):
            try:
                if demo_mode:
                    st.session_state.explanation = DEMO_EXPLANATION
                else:
                    with st.spinner("Writing the explanation..."):
                        st.session_state.explanation = gs.generate_explanation(rx, dc, flags, missing)
            except Exception as e:
                st.error(f"Could not generate the explanation: {e}")
        exp = st.session_state.explanation
        if exp:
            ca, cb = st.columns(2)
            ca.markdown(f'<div class="cb-card"><b>English</b><br><br>{esc(exp.get("english", ""))}</div>',
                        unsafe_allow_html=True)
            cb.markdown(f'<div class="cb-card"><b>தமிழ்</b><br><br>{esc(exp.get("tamil", ""))}</div>',
                        unsafe_allow_html=True)
            st.download_button("Download explanation (.txt)",
                               f'ENGLISH\n{exp.get("english", "")}\n\nதமிழ்\n{exp.get("tamil", "")}\n',
                               file_name="patient_explanation.txt")
            st.caption("AI-written. A healthcare professional should read it before it reaches the patient.")

            st.markdown("### Listen")
            components.html(voice_player_html(exp.get("english", ""), exp.get("tamil", "")), height=200)
            if st.button("Make MP3 audio (works in any browser)"):
                try:
                    with st.spinner("Creating audio..."):
                        st.session_state.audio = {"text": exp.get("english", "") + exp.get("tamil", ""),
                                                  "en": tts_mp3(exp.get("english", ""), "en"),
                                                  "ta": tts_mp3(exp.get("tamil", ""), "ta")}
                except Exception as e:
                    st.error(f"Could not create audio (needs internet and gTTS installed): {e}")
            aud = st.session_state.get("audio")
            if aud and aud["text"] == exp.get("english", "") + exp.get("tamil", ""):
                st.caption("English")
                st.audio(aud["en"], format="audio/mp3")
                st.caption("தமிழ்")
                st.audio(aud["ta"], format="audio/mp3")

# ---------- Ask CareBridge (voice + typing, shown at the bottom of the Patient explanation tab) ----------
with tab_exp:
    if st.session_state.prescription and st.session_state.discharge:
        st.divider()
        st.markdown("### Ask CareBridge")
        st.caption("Ask about the medicines by voice or by typing, in Tamil or English. "
                   "Answers come only from the uploaded documents.")
        rx = final_doc("rx", st.session_state.prescription)
        dc = final_doc("dc", st.session_state.discharge)
        flags = compare_medicines(rx["medicines"], dc["medicines"])
        missing = check_missing_info(rx, dc)
        st.session_state.setdefault("chat", [])
        quick = ["What changed in my medicines?", "எந்த மருந்து புதியது?", "When should I come back?"]
        picked = None
        for col, text in zip(st.columns(3), quick):
            if col.button(text, key=f"quick_{text}"):
                picked = text
        voice_lang = st.radio("Speak in", ["English", "Tamil"], horizontal=True, key="mic_lang")
        heard = mic_question("ta-IN" if voice_lang == "Tamil" else "en-IN", key="cb_mic")
        spoken = None
        if heard and heard.get("id") != st.session_state.get("last_mic_id"):
            st.session_state.last_mic_id = heard["id"]
            spoken = heard["text"]
        typed = st.chat_input("Or type your question (Tamil or English)")
        question = typed or picked or spoken
        if question:
            st.session_state.chat.append({"role": "user", "content": question})
            try:
                if demo_mode:
                    answer = demo_answer(question, dc, flags)
                else:
                    with st.spinner("Thinking..."):
                        answer = answer_question(st.session_state.chat, rx, dc, flags, missing)
            except Exception as e:
                answer = f"Sorry, I could not answer: {e}"
            st.session_state.chat.append({"role": "assistant", "content": answer})
        if st.button("Clear chat"):
            st.session_state.chat = []
        for m in st.session_state.chat:
            with st.chat_message(m["role"]):
                st.markdown(m["content"])
        if st.session_state.chat and st.session_state.chat[-1]["role"] == "assistant":
            components.html(speak_button_html(st.session_state.chat[-1]["content"]), height=60)

# ---------- tab 4: understanding check ----------
with tab_quiz:
    if not need_docs():
        dc = final_doc("dc", st.session_state.discharge)
        lang = st.radio("Question language", ["English", "Tamil"], horizontal=True)
        if st.button("Generate questions", type="primary"):
            try:
                if demo_mode:
                    st.session_state.questions[lang] = DEMO_QUESTIONS[lang]
                else:
                    with st.spinner("Preparing questions..."):
                        st.session_state.questions[lang] = gs.generate_questions(dc, lang)
                st.session_state.quiz_score = ""
            except Exception as e:
                st.error(f"Could not generate questions: {e}")
        qs = st.session_state.questions.get(lang)
        if qs:
            with st.form(f"quiz_{lang}"):
                for i, q in enumerate(qs):
                    st.radio(q["question"], q["options"], index=None, key=f"q_{lang}_{i}")
                submitted = st.form_submit_button("Check my answers")
            if submitted:
                score = 0
                for i, q in enumerate(qs):
                    chosen = st.session_state.get(f"q_{lang}_{i}")
                    right = q["options"][q["answer_index"]]
                    if chosen == right:
                        score += 1
                        st.success(f"Question {i + 1}: correct. {q.get('explanation', '')}")
                    else:
                        st.error(f"Question {i + 1}: the answer is {right}. {q.get('explanation', '')}")
                st.session_state.quiz_score = f"{score}/{len(qs)}"
                st.metric("Understanding score", st.session_state.quiz_score)
                if score < len(qs):
                    st.info("Some answers were missed. A nurse or pharmacist should go over these points again.")

# ---------- tab: medicine timetable ----------
with tab_sched:
    if not need_docs():
        rx = final_doc("rx", st.session_state.prescription)
        dc = final_doc("dc", st.session_state.discharge)
        flags = compare_medicines(rx["medicines"], dc["medicines"])
        tags = {}
        for f in flags:
            if f["type"] == "NEW_MEDICINE":
                tags[f["medicine"]] = "New"
            elif f["type"] in ("DOSE_CHANGED", "FREQUENCY_CHANGED", "ROUTE_CHANGED", "DURATION_CHANGED"):
                tags.setdefault(f["medicine"], "Changed")
        stopped = [f["medicine"] for f in flags if f["type"] == "NOT_CONTINUED"]
        st.markdown("### Daily medicine timetable")
        st.markdown(render_schedule_html(dc["medicines"], tags, stopped), unsafe_allow_html=True)
        st.caption("Made by simple rules from the written frequency. Confirm timings and food instructions "
                   "with your doctor or pharmacist.")
        
        st.markdown("### Medicine reminders")
        by_slot, _, _ = build_schedule(dc["medicines"])
        default_times = {"Morning": datetime.time(8, 0), "Afternoon": datetime.time(14, 0),
                         "Evening": datetime.time(18, 0), "Night": datetime.time(21, 0)}
        active = [s for s in SLOTS if by_slot[s]]
        times = {}
        if not active:
            st.info("No medicines with a clear time of day, so there is nothing to remind.")
        else:
            for col, slot in zip(st.columns(len(active)), active):
                times[slot] = col.time_input(f"{slot} time", value=default_times[slot],
                                             key=f"rem_{slot}").strftime("%H:%M")
            components.html(reminder_player_html(by_slot, times), height=300)
            st.download_button("Download phone calendar reminders (.ics)", make_ics(by_slot, times),
                               file_name="carebridge_reminders.ics", mime="text/calendar")
            st.caption("Browser reminders work while this app tab is open. The calendar file keeps "
                       "reminding your phone even when the app is closed.")
# ---------- tab 5: history ----------
with tab_hist:
    df = load_reviews()
    if df.empty:
        st.info("No saved reviews yet. Save one from the Review differences tab.")
    else:
        h1, h2 = st.columns(2)
        h1.metric("Reviews saved", len(df))
        h2.metric("Verified by a professional", int((df["status"] == "Verified by healthcare professional").sum()))
        st.dataframe(df.iloc[::-1], hide_index=True)
        st.download_button("Export history as CSV", df.to_csv(index=False).encode("utf-8"),
                           file_name="carebridge_reviews.csv", mime="text/csv")


# ---------- heart reacts to the review result (runs last, so it uses the newest data) ----------
# ---------- dashboard (runs last, so it uses the newest data) ----------
heart_level, heart_msg = risk_level()
dash_data = None
if st.session_state.prescription and st.session_state.discharge:
    _rx = final_doc("rx", st.session_state.prescription)
    _dc = final_doc("dc", st.session_state.discharge)
    dash_data = {"rx": _rx, "dc": _dc, "flags": compare_medicines(_rx["medicines"], _dc["medicines"]),
                 "missing": check_missing_info(_rx, _dc)}
render_command_center(cc_slot, heart_level, heart_msg, dash_data, st.session_state)
render_insights(insights_slot, dash_data, st.session_state)