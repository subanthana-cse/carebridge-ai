"""Speak your question: browser speech recognition (Chrome / Edge) sent back to Python, plus a Read-answer button."""
import json
import os
import re

import streamlit.components.v1 as components

_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "components", "mic")
try:
    _mic = components.declare_component("cb_mic", path=_DIR)
except Exception:  # keeps the app running if the component cannot be loaded
    _mic = None


def mic_question(lang="en-IN", key=None):
    """Returns {'text': ..., 'id': ...} after the person speaks, otherwise None."""
    if _mic is None:
        return None
    return _mic(lang=lang, key=key, default=None)


SPEAK = r"""
<style>
  html,body{margin:0;background:transparent;font-family:'DM Sans',system-ui,sans-serif}
  button{border:0;border-radius:12px;padding:8px 14px;font-weight:700;cursor:pointer;color:#6ee7b7;background:#0a241c;border:1px solid #14513f}
  button.on{color:#02150f;background:linear-gradient(135deg,#059669,#10b981)}
</style>
<button id="b" onclick="go()">🔊 Read answer aloud</button>
<button onclick="speechSynthesis.cancel();document.getElementById('b').classList.remove('on')">Stop</button>
<script>
const TEXT = __TEXT__, LANG = '__LANG__';
function go() {
  if (!('speechSynthesis' in window)) return;
  const b = document.getElementById('b');
  speechSynthesis.cancel();
  const u = new SpeechSynthesisUtterance(TEXT); u.lang = LANG;
  const v = speechSynthesis.getVoices().find(v => v.lang.replace('_', '-').toLowerCase().startsWith(LANG.slice(0, 2)));
  if (v) u.voice = v;
  u.onstart = () => b.classList.add('on'); u.onend = u.onerror = () => b.classList.remove('on');
  speechSynthesis.speak(u);
}
</script>
"""


def speak_button_html(text):
    lang = "ta-IN" if re.search(r"[\u0B80-\u0BFF]", text or "") else "en-IN"
    safe = json.dumps(text or "").replace("</", "<\\/")
    return SPEAK.replace("__TEXT__", safe).replace("__LANG__", lang)