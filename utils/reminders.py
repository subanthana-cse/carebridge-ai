"""Automatic medicine reminders: live browser notifications (while the app tab is open) + a phone calendar (.ics) file."""
import datetime
import json
import re
import uuid

from utils.discrepancy import duration_days

SLOT_TA = {"Morning": "காலை", "Afternoon": "மதியம்", "Evening": "மாலை", "Night": "இரவு"}


def _label(m):
    return " ".join(x for x in (m.get("name", ""), m.get("dose", "")) if x).strip()


def build_items(by_slot, times):
    items = []
    for slot, hhmm in times.items():
        meds = by_slot.get(slot, [])
        if not meds:
            continue
        names = ", ".join(_label(m) for m in meds)
        items.append({"slot": slot, "time": hhmm,
                      "en": f"Time for your {slot.lower()} medicines: {names}.",
                      "ta": f"{SLOT_TA[slot]} மருந்து எடுக்கும் நேரம்: {names}."})
    return items


PURE_JS = r"""
// An item is due if its time has passed today, it is less than GRACE minutes late, and it has not fired today yet.
const GRACE = 10;
function minutesOf(hhmm) { const p = hhmm.split(':'); return parseInt(p[0], 10) * 60 + parseInt(p[1], 10); }
function dateKey(d) { return d.getFullYear() + '-' + (d.getMonth() + 1) + '-' + d.getDate(); }
function dueItems(items, now, fired) {
  const nowMin = now.getHours() * 60 + now.getMinutes(), day = dateKey(now);
  return items.filter(it => { const m = minutesOf(it.time); return nowMin >= m && nowMin - m < GRACE && !fired[day + '|' + it.slot]; });
}
function nextItem(items, now) {
  const nowMin = now.getHours() * 60 + now.getMinutes();
  const sorted = items.slice().sort((a, b) => minutesOf(a.time) - minutesOf(b.time));
  for (const it of sorted) if (minutesOf(it.time) > nowMin) return { it, mins: minutesOf(it.time) - nowMin };
  if (!sorted.length) return null;
  return { it: sorted[0], mins: 1440 - nowMin + minutesOf(sorted[0].time) };
}
"""

PLAYER = r"""
<style>
  html,body{margin:0;background:transparent;font-family:'DM Sans',system-ui,sans-serif;color:#e6fff5}
  .box{padding:18px 22px;border-radius:22px;background:radial-gradient(circle at 12% 20%,#0d4a38 0%,#062219 60%,#04120e 100%);
       border:1px solid #14513f;box-shadow:inset 0 0 60px rgba(16,185,129,.15)}
  .top{display:flex;gap:14px;align-items:center}
  .bell{font-size:34px;filter:drop-shadow(0 0 10px rgba(16,185,129,.8))}
  .ring{animation:ring .9s ease-in-out 3}
  @keyframes ring{0%,100%{transform:rotate(0)}20%{transform:rotate(18deg)}40%{transform:rotate(-16deg)}60%{transform:rotate(10deg)}80%{transform:rotate(-8deg)}}
  #next{color:#8bb7a6;font-size:14px;margin-top:2px}
  .row{display:flex;flex-wrap:wrap;gap:10px;margin-top:14px;align-items:center}
  button{border:0;border-radius:12px;padding:9px 16px;font-weight:700;cursor:pointer;color:#02150f;background:linear-gradient(135deg,#059669,#10b981)}
  button.ghost{background:#0a241c;color:#6ee7b7;border:1px solid #14513f}
  select{background:#0a241c;color:#e6fff5;border:1px solid #14513f;border-radius:10px;padding:8px}
  #status{font-size:13px;color:#8bb7a6;margin-top:10px;min-height:18px}
  #banner{margin-top:10px;display:none;padding:12px 14px;border-radius:14px;background:rgba(245,158,11,.14);border:1px solid rgba(245,158,11,.5);color:#fde7b0}
  #banner button{margin-top:8px;padding:6px 12px}
  @media (prefers-reduced-motion:reduce){.ring{animation:none}}
</style>
<div class="box">
  <div class="top"><div class="bell" id="bell">🔔</div>
    <div><b>Automatic reminders</b><div id="next"></div></div></div>
  <div class="row">
    <button id="on">Turn on reminders</button>
    <button id="test" class="ghost">Send test notification</button>
    <select id="voice"><option value="en-IN">Speak in English</option><option value="ta-IN">Speak in Tamil</option><option value="off">No voice</option></select>
  </div>
  <div id="status"></div>
  <div id="banner"></div>
</div>
<script>
const ITEMS = __ITEMS__;
""" + PURE_JS + r"""
const $ = (id) => document.getElementById(id);
const store = { get(k) { try { return localStorage.getItem(k); } catch (e) { return null; } }, set(k, v) { try { localStorage.setItem(k, v); } catch (e) {} } };
const NotifyAPI = window.Notification || (window.parent && window.parent.Notification) || null;
let timer = null;
let fired = {};
try { fired = JSON.parse(store.get('cb_fired') || '{}'); } catch (e) { fired = {}; }
$('voice').value = store.get('cb_voice') || 'en-IN';
$('voice').onchange = () => store.set('cb_voice', $('voice').value);

function beep() {
  try {
    const ctx = new (window.AudioContext || window.webkitAudioContext)();
    [660, 880].forEach((f, i) => {
      const o = ctx.createOscillator(), g = ctx.createGain();
      o.frequency.value = f; g.gain.value = 0.15; o.connect(g); g.connect(ctx.destination);
      o.start(ctx.currentTime + i * 0.35); o.stop(ctx.currentTime + i * 0.35 + 0.3);
    });
  } catch (e) {}
}
function speak(text) {
  const lang = $('voice').value;
  if (lang === 'off' || !('speechSynthesis' in window)) return;
  try {
    speechSynthesis.cancel();
    const u = new SpeechSynthesisUtterance(text); u.lang = lang;
    const v = speechSynthesis.getVoices().find(v => v.lang.replace('_', '-').toLowerCase().startsWith(lang.slice(0, 2)));
    if (v) u.voice = v;
    speechSynthesis.speak(u);
  } catch (e) {}
}
function fire(it, isTest) {
  const lang = $('voice').value, text = lang === 'ta-IN' ? it.ta : it.en;
  const title = (isTest ? 'Test: ' : '') + '💊 ' + it.slot + ' medicines (' + it.time + ')';
  let shown = false;
  try { if (NotifyAPI && NotifyAPI.permission === 'granted') { new NotifyAPI(title, { body: text, requireInteraction: true, tag: 'cb-' + it.slot }); shown = true; } } catch (e) {}
  const b = $('banner');
  b.style.display = 'block';
  b.innerHTML = '<b>' + title + '</b><br>' + text + (shown ? '' : '<br><small>(Browser notification is off, so this alert is shown here.)</small>') + '<br><button class="ghost" onclick="this.parentNode.style.display=\'none\'">Done</button>';
  const bell = $('bell'); bell.classList.remove('ring'); void bell.offsetWidth; bell.classList.add('ring');
  beep(); speak(text);
}
function tick() {
  const now = new Date();
  for (const it of dueItems(ITEMS, now, fired)) {
    fired[dateKey(now) + '|' + it.slot] = 1; store.set('cb_fired', JSON.stringify(fired)); fire(it, false);
  }
  const n = nextItem(ITEMS, now);
  $('next').textContent = n ? 'Next: ' + n.it.slot + ' at ' + n.it.time + ' (in ' + Math.floor(n.mins / 60) + 'h ' + (n.mins % 60) + 'm)' : 'No reminders set';
}
function start() { if (timer) clearInterval(timer); tick(); timer = setInterval(tick, 10000); }
async function enable() {
  let perm = 'unsupported';
  try { if (NotifyAPI) perm = NotifyAPI.permission === 'default' ? await NotifyAPI.requestPermission() : NotifyAPI.permission; } catch (e) {}
  store.set('cb_on', '1'); start(); beep();
  $('status').textContent = perm === 'granted'
    ? 'Reminders are ON. Keep this app tab open (it can be in the background).'
    : 'Reminders are ON with in-page alerts and sound. Browser notifications are ' + perm + '; allow them in the browser site settings for pop-ups.';
}
$('on').onclick = enable;
$('test').onclick = async () => {
  try { if (NotifyAPI && NotifyAPI.permission === 'default') await NotifyAPI.requestPermission(); } catch (e) {}
  fire(ITEMS[0] || { slot: 'Test', time: 'now', en: 'This is a test reminder.', ta: 'இது ஒரு சோதனை நினைவூட்டல்.' }, true);
};
tick();
if (store.get('cb_on') === '1') { start(); $('status').textContent = 'Reminders are ON. Keep this app tab open.'; }
</script>
"""


def reminder_player_html(by_slot, times):
    return PLAYER.replace("__ITEMS__", json.dumps(build_items(by_slot, times)))


def _esc(text):
    return text.replace("\\", "\\\\").replace(";", "\\;").replace(",", "\\,").replace("\n", "\\n")


def make_ics(by_slot, times, start=None):
    """Daily repeating calendar events with an alarm, so phones remind you even when the app is closed."""
    today = start or datetime.date.today()
    stamp = datetime.datetime.now(datetime.timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    out = ["BEGIN:VCALENDAR", "VERSION:2.0", "PRODID:-//CareBridge AI//Medicine reminders//EN", "CALSCALE:GREGORIAN"]
    for slot, hhmm in times.items():
        meds = by_slot.get(slot, [])
        if not meds:
            continue
        days = [d for d in (duration_days(m.get("duration", "")) for m in meds) if isinstance(d, (int, float))]
        count = max(1, min(365, int(max(days)))) if days else 30
        h, mnt = (int(x) for x in hhmm.split(":"))
        begin = datetime.datetime.combine(today, datetime.time(h, mnt))
        if begin < datetime.datetime.now():
            begin += datetime.timedelta(days=1)
        end = begin + datetime.timedelta(minutes=10)
        names = ", ".join(_label(m) for m in meds)
        out += ["BEGIN:VEVENT", f"UID:{uuid.uuid4()}@carebridge", f"DTSTAMP:{stamp}",
                f"DTSTART:{begin.strftime('%Y%m%dT%H%M%S')}", f"DTEND:{end.strftime('%Y%m%dT%H%M%S')}",
                f"RRULE:FREQ=DAILY;COUNT={count}",
                "SUMMARY:" + _esc(f"{slot} medicines: {names}"),
                "DESCRIPTION:" + _esc("Review-based reminder from CareBridge AI. Confirm timings with your doctor or pharmacist."),
                "BEGIN:VALARM", "TRIGGER:PT0M", "ACTION:DISPLAY", "DESCRIPTION:" + _esc(f"{slot} medicines"), "END:VALARM",
                "END:VEVENT"]
    out.append("END:VCALENDAR")
    return "\r\n".join(out) + "\r\n"