"""Voice player with a heart that beats while the explanation is spoken (browser speech) + optional MP3."""
import io
import json

PLAYER = r"""
<style>
  html,body{margin:0;background:transparent;font-family:'DM Sans',system-ui,sans-serif;color:#e6fff5}
  .box{display:flex;gap:22px;align-items:center;padding:18px 22px;border-radius:22px;
       background:radial-gradient(circle at 15% 50%,#0d4a38 0%,#062219 60%,#04120e 100%);
       border:1px solid #14513f;box-shadow:inset 0 0 60px rgba(16,185,129,.15)}
  .heartwrap{position:relative;width:110px;height:110px;flex:none}
  .heartwrap svg{width:100%;height:100%;filter:drop-shadow(0 0 12px rgba(16,185,129,.8))}
  .ring{position:absolute;inset:0;border-radius:50%;border:2px solid #34d399;opacity:0}
  .speaking .heart{animation:beat .83s ease-in-out infinite;transform-origin:50% 55%}
  .speaking .ring{animation:ring .83s ease-out infinite}
  @keyframes beat{0%,100%{transform:scale(1)}10%{transform:scale(1.16)}30%{transform:scale(1.07)}}
  @keyframes ring{0%{transform:scale(.7);opacity:.7}100%{transform:scale(1.5);opacity:0}}
  .right{flex:1;min-width:0}
  .bars{display:flex;align-items:center;gap:3px;height:48px}
  .bars i{display:block;width:5px;height:6px;border-radius:3px;background:linear-gradient(#6ee7b7,#10b981);transition:height .09s}
  .row{display:flex;flex-wrap:wrap;gap:10px;margin-top:10px;align-items:center}
  button{border:0;border-radius:12px;padding:9px 16px;font-weight:700;cursor:pointer;color:#02150f;
         background:linear-gradient(135deg,#059669,#10b981);box-shadow:0 6px 16px rgba(16,185,129,.35)}
  button.stop{background:#0a241c;color:#6ee7b7;border:1px solid #14513f;box-shadow:none}
  select{background:#0a241c;color:#e6fff5;border:1px solid #14513f;border-radius:10px;padding:8px}
  #status{font-size:13px;color:#8bb7a6;margin-top:8px;min-height:18px}
  @media (prefers-reduced-motion:reduce){.speaking .heart,.speaking .ring{animation:none}}
</style>
<div class="box" id="box">
  <div class="heartwrap">
    <div class="ring"></div>
    <svg viewBox="0 0 32 29"><path class="heart" d="M16 28 C16 28 1 18 1 9 C1 4 5 1 9 1 C12 1 15 3 16 6 C17 3 20 1 23 1 C27 1 31 4 31 9 C31 18 16 28 16 28Z"
      fill="#0f9f6e" stroke="#6ee7b7" stroke-width="1"/></svg>
  </div>
  <div class="right">
    <div class="bars" id="bars"></div>
    <div class="row">
      <button onclick="speak(EN,'en-IN')">Listen in English</button>
      <button onclick="speak(TA,'ta-IN')">தமிழில் கேளுங்கள்</button>
      <button class="stop" onclick="stopAll()">Stop</button>
      <select id="rate"><option value="0.8">Slow</option><option value="0.95" selected>Normal</option><option value="1.15">Fast</option></select>
    </div>
    <div id="status">Press a button to hear the explanation.</div>
  </div>
</div>
<script>
const EN = __EN__, TA = __TA__;
const box = document.getElementById('box'), bars = document.getElementById('bars'), statusEl = document.getElementById('status');
for (let i = 0; i < 30; i++) bars.appendChild(document.createElement('i'));
let timer = null;
function setSpeaking(on) {
  box.classList.toggle('speaking', on);
  clearInterval(timer);
  const bs = bars.children;
  if (on) timer = setInterval(() => { for (const b of bs) b.style.height = (6 + Math.random() * 40) + 'px'; }, 110);
  else for (const b of bs) b.style.height = '6px';
}
function pick(lang) {
  const vs = speechSynthesis.getVoices(), norm = s => s.toLowerCase().replace('_', '-');
  return vs.find(v => norm(v.lang) === norm(lang)) || vs.find(v => norm(v.lang).startsWith(lang.slice(0, 2)));
}
function speak(text, lang) {
  if (!('speechSynthesis' in window)) { statusEl.textContent = 'This browser has no speech support. Use the MP3 option below.'; return; }
  speechSynthesis.cancel();
  const u = new SpeechSynthesisUtterance(text);
  u.lang = lang;
  const v = pick(lang);
  if (v) { u.voice = v; statusEl.textContent = 'Voice: ' + v.name; }
  else statusEl.textContent = 'No ' + (lang.startsWith('ta') ? 'Tamil' : 'English') + ' voice on this browser. Try Microsoft Edge, or use the MP3 option below.';
  u.rate = parseFloat(document.getElementById('rate').value);
  u.onstart = () => setSpeaking(true);
  u.onend = u.onerror = () => setSpeaking(false);
  speechSynthesis.speak(u);
}
function stopAll() { speechSynthesis.cancel(); setSpeaking(false); }
speechSynthesis.onvoiceschanged = () => {};
</script>
"""


def voice_player_html(text_en, text_ta):
    def js(s):
        return json.dumps(s or "").replace("</", "<\\/")
    return PLAYER.replace("__EN__", js(text_en)).replace("__TA__", js(text_ta))


def tts_mp3(text, lang):
    """Server-side MP3 via gTTS (needs internet). lang: 'en' or 'ta'."""
    from gtts import gTTS
    buf = io.BytesIO()
    gTTS(text=text, lang=lang).write_to_fp(buf)
    return buf.getvalue()