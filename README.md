# CareBridge AI 2.0: 3D Healthcare Dashboard
[![Open in Streamlit](https://static.streamlit.io/badges/streamlit_badge_black_white.svg)](https://https://subanthana-cse-carebridge-ai-app-hyplp6.streamlit.app/.streamlit.app)

**Live demo:** https://subanthana-cse-carebridge-ai-app-hyplp6.streamlit.app/.streamlit.app
Streamlit + Gemini + a Three.js 3D heart. Compares a previous prescription with a discharge summary,
flags medicine differences and missing information, and explains it in Tamil and English.

> Hackathon prototype, not a clinically validated medical system. Medicine differences are review flags,
> not proof of errors. A healthcare professional must verify them.

## Run
```bash
python -m venv .venv
.venv\Scripts\activate          # Windows   (Mac/Linux: source .venv/bin/activate)
pip install -r requirements.txt
copy .env.example .env          # Mac/Linux: cp .env.example .env  then paste your Gemini key
streamlit run app.py
```
No key? Turn on Demo mode in the sidebar and use the synthetic data.

## Structure
- `app.py` Streamlit frontend (tabs, 3D hero, review flow)
- `utils/theme.py` emerald CSS and the 3D beating heart
- `utils/gemini_service.py` Gemini extraction, explanation, questions
- `utils/discrepancy.py` rule-based differences and missing-info checks
- `utils/storage.py` review history CSV
- `utils/demo_data.py` synthetic demo data
