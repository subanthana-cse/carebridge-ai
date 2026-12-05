"""Extra UI polish: buttons, tabs, uploader, inputs, chat, metrics. Call inject_polish() right after inject_css()."""
import streamlit as st

CSS = """
<style>
:root{
  --em:#10b981; --em2:#34d399; --mint:#6ee7b7; --deep:#059669; --ink:#02150f;
  --edge:#14513f; --text:#e6fff5; --muted:#8bb7a6;
}

/* ---------- page ---------- */
[data-testid="stMainBlockContainer"]{ animation:cbIn .5s ease both; max-width:1200px; padding-top:2rem; }
@keyframes cbIn{ from{opacity:0; transform:translateY(10px)} to{opacity:1; transform:none} }
::selection{ background:rgba(16,185,129,.4); }
::-webkit-scrollbar{ width:10px; height:10px; }
::-webkit-scrollbar-track{ background:#04120e; }
::-webkit-scrollbar-thumb{ background:#14513f; border-radius:10px; }
::-webkit-scrollbar-thumb:hover{ background:#1c7a5f; }
[data-testid="stMarkdownContainer"] h3{ position:relative; padding-bottom:.4rem; }
[data-testid="stMarkdownContainer"] h3::after{ content:''; position:absolute; left:0; bottom:0; width:48px; height:3px;
  border-radius:3px; background:linear-gradient(90deg,#10b981,rgba(16,185,129,0)); }
hr{ border:0 !important; height:1px !important; background:linear-gradient(90deg,transparent,#14513f,transparent) !important; }

/* ---------- buttons ---------- */
.stButton > button, .stDownloadButton > button,
[data-testid="stBaseButton-secondary"], [data-testid="stBaseButton-primary"],
[data-testid="stBaseButton-secondaryFormSubmit"], [data-testid="stBaseButton-primaryFormSubmit"]{
  position:relative; overflow:hidden; border-radius:999px !important; padding:.62rem 1.5rem !important;
  border:1px solid rgba(110,231,183,.4) !important; color:var(--ink) !important; font-weight:700 !important;
  letter-spacing:.01em; background:linear-gradient(135deg,#059669 0%,#10b981 55%,#34d399 100%) !important;
  box-shadow:0 8px 22px rgba(16,185,129,.35), inset 0 1px 0 rgba(255,255,255,.35) !important;
  transition:transform .18s ease, box-shadow .18s ease, filter .18s ease !important;
}
.stButton > button *, .stDownloadButton > button *,
[data-testid="stBaseButton-secondary"] *, [data-testid="stBaseButton-primary"] *{ color:inherit !important; font-weight:inherit !important; }
.stButton > button::after, .stDownloadButton > button::after,
[data-testid="stBaseButton-secondary"]::after, [data-testid="stBaseButton-primary"]::after{
  content:''; position:absolute; top:0; left:-80%; width:50%; height:100%; pointer-events:none;
  background:linear-gradient(120deg,transparent,rgba(255,255,255,.5),transparent); transform:skewX(-20deg);
  transition:left .6s ease;
}
.stButton > button:hover, .stDownloadButton > button:hover,
[data-testid="stBaseButton-secondary"]:hover, [data-testid="stBaseButton-primary"]:hover{
  transform:translateY(-2px) scale(1.025); filter:brightness(1.07);
  box-shadow:0 14px 30px rgba(16,185,129,.55), inset 0 1px 0 rgba(255,255,255,.45) !important; color:var(--ink) !important;
}
.stButton > button:hover::after, .stDownloadButton > button:hover::after,
[data-testid="stBaseButton-secondary"]:hover::after, [data-testid="stBaseButton-primary"]:hover::after{ left:130%; }
.stButton > button:active, .stDownloadButton > button:active,
[data-testid="stBaseButton-secondary"]:active, [data-testid="stBaseButton-primary"]:active{ transform:translateY(0) scale(.97); }
.stButton > button:focus-visible, .stDownloadButton > button:focus-visible,
[data-testid="stBaseButton-secondary"]:focus-visible, [data-testid="stBaseButton-primary"]:focus-visible{
  outline:3px solid rgba(110,231,183,.6) !important; outline-offset:2px;
}
.stButton > button:disabled, [data-testid="stBaseButton-secondary"]:disabled{ opacity:.45; filter:grayscale(.4); transform:none; box-shadow:none !important; }

/* main call-to-action buttons (type="primary") glow gently */
[data-testid="stBaseButton-primary"]{ animation:cbGlow 2.6s ease-in-out infinite; }
@keyframes cbGlow{ 0%,100%{ box-shadow:0 8px 22px rgba(16,185,129,.35), inset 0 1px 0 rgba(255,255,255,.35); }
                   50%{ box-shadow:0 10px 32px rgba(52,211,153,.65), inset 0 1px 0 rgba(255,255,255,.45); } }

/* quick-question chips */
[class*="st-key-quick_"] button{
  background:rgba(16,185,129,.10) !important; color:var(--mint) !important; border:1px solid var(--edge) !important;
  border-radius:14px !important; box-shadow:none !important; font-weight:600 !important; padding:.55rem 1rem !important; animation:none;
}
[class*="st-key-quick_"] button::after{ display:none; }
[class*="st-key-quick_"] button:hover{
  background:rgba(16,185,129,.22) !important; border-color:var(--em2) !important; transform:translateY(-2px);
  box-shadow:0 8px 18px rgba(16,185,129,.25) !important; filter:none;
}

/* ---------- tabs ---------- */
div[data-baseweb="tab-list"]{
  gap:6px; padding:6px; width:fit-content; max-width:100%; overflow-x:auto; border:1px solid var(--edge);
  border-radius:999px; background:rgba(10,36,28,.75); backdrop-filter:blur(6px); box-shadow:0 10px 30px rgba(0,0,0,.3);
}
div[data-baseweb="tab-highlight"], div[data-baseweb="tab-border"]{ display:none !important; }
button[data-baseweb="tab"]{
  height:auto !important; padding:.5rem 1.15rem !important; border-radius:999px !important; color:var(--muted) !important;
  background:transparent !important; border:0 !important;
  transition:background .2s ease, color .2s ease, transform .2s ease;
}
button[data-baseweb="tab"] *{ color:inherit !important; }
button[data-baseweb="tab"]:hover{ background:rgba(16,185,129,.14) !important; color:var(--text) !important; transform:translateY(-1px); }
button[data-baseweb="tab"][aria-selected="true"]{
  color:var(--ink) !important; font-weight:700; background:linear-gradient(135deg,#059669,#34d399) !important;
  box-shadow:0 6px 18px rgba(16,185,129,.4);
}
div[data-baseweb="tab-panel"]{ padding-top:1.3rem; }

/* ---------- uploader ---------- */
[data-testid="stFileUploaderDropzone"]{
  border:2px dashed rgba(52,211,153,.5) !important; border-radius:18px !important;
  background:linear-gradient(160deg,rgba(20,81,63,.35),rgba(10,36,28,.7)) !important;
  transition:border-color .2s ease, box-shadow .2s ease, transform .2s ease;
}
[data-testid="stFileUploaderDropzone"]:hover{
  border-color:var(--mint) !important; transform:translateY(-2px); box-shadow:0 12px 28px rgba(16,185,129,.25);
}

/* ---------- inputs ---------- */
div[data-baseweb="input"], div[data-baseweb="textarea"], div[data-baseweb="select"] > div{
  border-radius:14px !important; border:1px solid var(--edge) !important; background:rgba(10,36,28,.8) !important;
  transition:border-color .2s ease, box-shadow .2s ease;
}
div[data-baseweb="base-input"]{ background:transparent !important; }
div[data-baseweb="input"]:focus-within, div[data-baseweb="textarea"]:focus-within, div[data-baseweb="select"] > div:focus-within{
  border-color:var(--em2) !important; box-shadow:0 0 0 3px rgba(52,211,153,.25) !important;
}
div[role="radiogroup"] > label{
  background:rgba(16,185,129,.07); border:1px solid var(--edge); border-radius:14px; padding:.35rem .9rem;
  margin-right:.4rem; transition:background .2s ease, border-color .2s ease, transform .2s ease;
}
div[role="radiogroup"] > label:hover{ background:rgba(16,185,129,.16); border-color:var(--em2); transform:translateY(-1px); }
div[role="radiogroup"] > label:has(input:checked){ background:rgba(16,185,129,.24); border-color:var(--mint); }

/* ---------- chat ---------- */
[data-testid="stChatMessage"]{
  background:linear-gradient(160deg,rgba(20,81,63,.32),rgba(10,36,28,.72)); border:1px solid var(--edge);
  border-radius:18px; padding:.9rem 1.1rem; margin-bottom:.6rem; animation:cbIn .35s ease both;
}
[data-testid="stChatInput"]{ border-radius:999px !important; border:1px solid var(--edge) !important; background:rgba(10,36,28,.85) !important; }
[data-testid="stChatInput"]:focus-within{ border-color:var(--em2) !important; box-shadow:0 0 0 3px rgba(52,211,153,.25); }
[data-testid="stChatInput"] textarea{ background:transparent !important; }
[data-testid="stChatInputSubmitButton"]{ border-radius:50% !important; background:linear-gradient(135deg,#059669,#34d399) !important; color:var(--ink) !important; }

/* ---------- metrics, alerts, expanders, tables ---------- */
div[data-testid="stMetric"]{ transition:transform .2s ease, box-shadow .2s ease; }
div[data-testid="stMetric"]:hover{ transform:translateY(-3px); box-shadow:0 12px 26px rgba(16,185,129,.2); }
[data-testid="stMetricValue"]{ font-family:'Fraunces',serif; background:linear-gradient(120deg,#e6fff5,#6ee7b7);
  -webkit-background-clip:text; background-clip:text; color:transparent !important; }
[data-testid="stMetricLabel"]{ color:var(--muted) !important; }
[data-testid="stAlert"]{ border-radius:16px !important; border:1px solid var(--edge) !important; }
[data-testid="stExpander"]{ border:1px solid var(--edge) !important; border-radius:16px !important; background:rgba(10,36,28,.5); }
[data-testid="stDataFrame"], [data-testid="stDataEditor"]{ border-radius:16px; overflow:hidden; border:1px solid var(--edge); }
section[data-testid="stSidebar"] [data-testid="stMarkdownContainer"] h3{ color:var(--mint); }

@media (prefers-reduced-motion: reduce){
  *{ animation:none !important; transition:none !important; }
}
</style>
"""


def inject_polish():
    st.markdown(CSS, unsafe_allow_html=True)