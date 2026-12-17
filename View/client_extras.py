"""Browser-side extras, added to the page once by a tiny hidden frame:

- Voice typing (🎤): speak and the words are written into the message box (Web Speech API).
- Voice chat (〰): speak, SARA answers, and reads the answer aloud; then listens again.
- Idle check: after 8 minutes without activity "Are you there?" is shown for 2 minutes; after 10 minutes
  the user is logged out (the page reloads with ?logout=idle and the session's data is gone).
- A small SARA pet that can be dragged with a mouse or a finger and springs back home.
- A money plant: tap once and taka notes grow on its branches; tap again and they blow away.

Nothing here reads or sends user data anywhere; speech recognition is done by the browser itself.
"""
import json

import config


def extras_html(lang: str, logged_in: bool) -> str:
    settings = {"lang": "bn-BD" if lang == "bn" else "en-US", "loggedIn": bool(logged_in),
                "warn": config.IDLE_WARN_SECONDS, "logout": config.IDLE_LOGOUT_SECONDS,
                "text": TEXT["bn" if lang == "bn" else "en"]}
    data = json.dumps(settings, ensure_ascii=False).replace("</", "<\\/")
    return "<!doctype html><html><body><script>" + SCRIPT.replace("__SETTINGS__", data) + "</script></body></html>"


TEXT = {
    "en": {"mic": "Voice typing", "voice": "Voice chat with SARA", "listening": "Listening… speak now",
           "nosupport": "Voice works in Chrome, Edge or Safari. Please type your question.",
           "idleTitle": "Are you there?", "idleBody": "Do you have any more questions? For your safety you will be "
           "logged out soon if there is no activity.", "here": "I'm here", "pet": "Drag me!",
           "plant": "Tap the money plant"},
    "bn": {"mic": "ভয়েস টাইপিং", "voice": "সারার সাথে ভয়েস চ্যাট", "listening": "শুনছি… এখন বলুন",
           "nosupport": "ভয়েস Chrome, Edge বা Safari-তে কাজ করে। অনুগ্রহ করে লিখে প্রশ্ন করুন।",
           "idleTitle": "আপনি কি আছেন?", "idleBody": "আর কোনো প্রশ্ন আছে কি? নিরাপত্তার জন্য কিছুক্ষণ কোনো কাজ না হলে "
           "আপনাকে লগ আউট করা হবে।", "here": "আমি আছি", "pet": "আমাকে টেনে সরান!", "plant": "মানি প্ল্যান্টে চাপ দিন"},
}

SCRIPT = r"""
(function () {
  const S = __SETTINGS__;
  let P, W;
  try { P = window.parent.document; W = window.parent; P.body; } catch (e) { return; }
  W.SARA_SETTINGS = S;                       // refreshed on every run (language, login state)
  if (W.SARA_READY) { W.SARA_REFRESH && W.SARA_REFRESH(); return; }
  W.SARA_READY = true;

  const code = function () {
    const W = window, P = document;
    const T = () => W.SARA_SETTINGS.text;
    const css = `
    .sara-vbtn{position:absolute;bottom:10px;width:34px;height:34px;border-radius:50%;border:none;background:transparent;
      color:#0b3d91;cursor:pointer;display:grid;place-items:center;z-index:5;font-size:18px;transition:background .2s}
    .sara-vbtn:hover{background:#eef3ff}.sara-vbtn.on{background:#e53935;color:#fff;animation:saraPulse 1.2s infinite}
    .sara-vbtn svg{width:19px;height:19px}
    @keyframes saraPulse{0%{box-shadow:0 0 0 0 rgba(229,57,53,.5)}100%{box-shadow:0 0 0 12px rgba(229,57,53,0)}}
    .sara-toast{position:fixed;left:50%;bottom:110px;transform:translateX(-50%);background:#0b3d91;color:#fff;
      padding:8px 14px;border-radius:999px;font-size:14px;z-index:99999;box-shadow:0 6px 18px rgba(0,0,0,.18)}
    #sara-idle{position:fixed;inset:0;background:rgba(8,26,61,.45);display:none;place-items:center;z-index:100000}
    #sara-idle .box{background:#fff;border-radius:16px;padding:22px 24px;max-width:340px;width:86vw;text-align:center;
      box-shadow:0 18px 40px rgba(0,0,0,.25);font-family:inherit}
    #sara-idle h3{margin:0 0 6px;color:#0b3d91}#sara-idle p{margin:0 0 14px;color:#44505c;font-size:14px}
    #sara-idle .cd{font-weight:700;color:#e0a800;font-size:20px;margin-bottom:12px}
    #sara-idle button{background:#0b3d91;color:#fff;border:none;border-radius:999px;padding:9px 22px;font-size:15px;cursor:pointer}
    #sara-pet{position:fixed;right:26px;top:86px;width:64px;height:78px;z-index:9990;cursor:grab;touch-action:none;
      user-select:none;-webkit-user-select:none;transition:transform .7s cubic-bezier(.34,1.56,.64,1)}
    #sara-pet.drag{transition:none;cursor:grabbing}
    #sara-pet .bob{animation:saraBob 2.6s ease-in-out infinite;transform-origin:50% 100%}
    #sara-pet.drag .bob{animation:saraWiggle .35s ease-in-out infinite}
    #sara-pet .eye{animation:saraBlink 4s infinite;transform-origin:center}
    #sara-pet .tip{position:absolute;top:-22px;left:50%;transform:translateX(-50%);background:#0b3d91;color:#fff;
      font-size:11px;padding:2px 8px;border-radius:999px;white-space:nowrap;opacity:0;transition:opacity .3s;pointer-events:none}
    #sara-pet:hover .tip{opacity:1}
    @keyframes saraBob{0%,100%{transform:translateY(0)}50%{transform:translateY(-6px)}}
    @keyframes saraWiggle{0%,100%{transform:rotate(-8deg)}50%{transform:rotate(8deg)}}
    @keyframes saraBlink{0%,92%,100%{transform:scaleY(1)}95%{transform:scaleY(.1)}}
    #sara-plant{position:fixed;right:20px;bottom:96px;width:82px;height:104px;z-index:9989;cursor:pointer;
      user-select:none;-webkit-user-select:none;touch-action:manipulation}
    #sara-plant svg.pl{width:100%;height:100%;transition:transform .2s}#sara-plant:active svg.pl{transform:scale(.95)}
    #sara-plant .tip{position:absolute;top:-20px;right:0;background:#1b7f3b;color:#fff;font-size:11px;padding:2px 8px;
      border-radius:999px;white-space:nowrap;opacity:0;transition:opacity .3s;pointer-events:none}
    #sara-plant:hover .tip{opacity:1}
    .sara-note{position:fixed;width:30px;height:16px;z-index:9991;pointer-events:none;transform:scale(0);
      transition:transform .35s cubic-bezier(.34,1.56,.64,1)}
    .sara-note.show{transform:scale(1) rotate(var(--r))}
    .sara-note.fly{transition:transform 1.9s cubic-bezier(.45,.05,.55,.95),opacity 1.9s ease-in;opacity:0}
    @media (max-width:640px){#sara-pet{width:46px;height:56px;right:12px;top:70px}
      #sara-plant{width:58px;height:74px;right:10px;bottom:92px}}
    @media (max-width:330px){#sara-pet,#sara-plant{display:none}}
    `;
    const style = P.createElement("style"); style.textContent = css; P.head.appendChild(style);

    // ---------------------------------------------------------------- helpers
    function toast(msg, ms) {
      const t = P.createElement("div"); t.className = "sara-toast"; t.textContent = msg; P.body.appendChild(t);
      setTimeout(() => t.remove(), ms || 2500);
    }
    function textarea() { return P.querySelector('[data-testid="stChatInputTextArea"], [data-testid="stChatInput"] textarea'); }
    function setText(value) {
      const ta = textarea(); if (!ta) return;
      const setter = Object.getOwnPropertyDescriptor(W.HTMLTextAreaElement.prototype, "value").set;
      setter.call(ta, value); ta.dispatchEvent(new Event("input", { bubbles: true })); ta.focus();
    }
    function submit() {
      const b = P.querySelector('[data-testid="stChatInputSubmitButton"]'); if (b && !b.disabled) b.click();
    }

    // ---------------------------------------------------------------- voice
    const Rec = W.SpeechRecognition || W.webkitSpeechRecognition;
    let rec = null, mode = null;              // mode: "dictate" | "chat"
    let voiceChat = sessionStorage.getItem("sara-voice") === "1";
    const micSvg = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round"><rect x="9" y="2" width="6" height="12" rx="3"/><path d="M5 10a7 7 0 0 0 14 0M12 17v4"/></svg>';
    const waveSvg = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round"><path d="M4 10v4M8 6v12M12 9v6M16 4v16M20 10v4"/></svg>';
    function stopRec() { if (rec) { try { rec.onend = null; rec.stop(); } catch (e) {} rec = null; } refreshButtons(); }
    function listen(kind) {
      if (!Rec) { toast(T().nosupport, 3500); return; }
      stopRec(); mode = kind;
      rec = new Rec(); rec.lang = W.SARA_SETTINGS.lang; rec.interimResults = true; rec.continuous = false;
      let finalText = "";
      rec.onresult = (e) => {
        let interim = "";
        for (let i = e.resultIndex; i < e.results.length; i++) {
          if (e.results[i].isFinal) finalText += e.results[i][0].transcript; else interim += e.results[i][0].transcript;
        }
        setText((finalText + interim).trim());
      };
      rec.onerror = () => { stopRec(); };
      rec.onend = () => {
        const said = finalText.trim(); rec = null; refreshButtons();
        if (said && kind === "chat") { setText(said); setTimeout(submit, 150); }
      };
      try { rec.start(); toast(T().listening, 1800); } catch (e) { rec = null; }
      refreshButtons();
    }
    function refreshButtons() {
      const m = P.getElementById("sara-mic"), v = P.getElementById("sara-voice");
      if (m) m.classList.toggle("on", !!rec && mode === "dictate");
      if (v) v.classList.toggle("on", voiceChat);
    }
    function addButtons() {
      const box = P.querySelector('[data-testid="stChatInput"]');
      if (!box || P.getElementById("sara-mic")) return;
      box.style.position = "relative";
      const ta = textarea(); if (ta) ta.style.paddingRight = "120px";
      const mic = P.createElement("button"); mic.id = "sara-mic"; mic.type = "button"; mic.className = "sara-vbtn";
      mic.innerHTML = micSvg; mic.title = T().mic; mic.setAttribute("aria-label", T().mic); mic.style.right = "92px";
      mic.onclick = () => { if (rec && mode === "dictate") stopRec(); else listen("dictate"); };
      const voice = P.createElement("button"); voice.id = "sara-voice"; voice.type = "button"; voice.className = "sara-vbtn";
      voice.innerHTML = waveSvg; voice.title = T().voice; voice.setAttribute("aria-label", T().voice); voice.style.right = "54px";
      voice.onclick = () => {
        voiceChat = !voiceChat; sessionStorage.setItem("sara-voice", voiceChat ? "1" : "0");
        if (voiceChat) { markAllSpoken(); listen("chat"); } else { stopRec(); W.speechSynthesis && W.speechSynthesis.cancel(); }
        refreshButtons();
      };
      box.appendChild(mic); box.appendChild(voice); refreshButtons();
    }
    // Read SARA's newest answer aloud in voice chat, then listen again.
    function spokenSet() { try { return new Set(JSON.parse(sessionStorage.getItem("sara-spoken") || "[]")); } catch (e) { return new Set(); } }
    function saveSpoken(s) { sessionStorage.setItem("sara-spoken", JSON.stringify([...s].slice(-200))); }
    function markAllSpoken() { const s = spokenSet(); P.querySelectorAll(".sara-say").forEach(m => s.add(m.dataset.key)); saveSpoken(s); }
    function speakNew() {
      if (!voiceChat || !W.speechSynthesis) return;
      const marks = P.querySelectorAll(".sara-say"); if (!marks.length) return;
      const last = marks[marks.length - 1]; const s = spokenSet();
      if (s.has(last.dataset.key)) return;
      s.add(last.dataset.key); saveSpoken(s);
      const u = new SpeechSynthesisUtterance(last.dataset.say || "");
      u.lang = W.SARA_SETTINGS.lang; u.rate = 1.02;
      const v = W.speechSynthesis.getVoices().find(x => x.lang && x.lang.toLowerCase().startsWith(u.lang.slice(0, 2)));
      if (v) u.voice = v;
      u.onend = () => { if (voiceChat) setTimeout(() => listen("chat"), 300); };
      W.speechSynthesis.cancel(); W.speechSynthesis.speak(u);
    }

    // ---------------------------------------------------------------- idle check
    let last = Date.now(), warned = false;
    const idle = P.createElement("div"); idle.id = "sara-idle";
    idle.innerHTML = '<div class="box" role="alertdialog"><h3></h3><p></p><div class="cd"></div><button type="button"></button></div>';
    P.body.appendChild(idle);
    idle.querySelector("button").onclick = () => { activity(); };
    function activity() { last = Date.now(); if (warned) { warned = false; idle.style.display = "none"; } }
    ["mousemove", "mousedown", "keydown", "touchstart", "scroll", "wheel"].forEach(e => P.addEventListener(e, activity, { passive: true }));
    setInterval(() => {
      const st = W.SARA_SETTINGS; if (!st.loggedIn) { last = Date.now(); return; }
      const quiet = (Date.now() - last) / 1000;
      if (quiet >= st.logout) {
        const url = new URL(W.location.href); url.search = "?logout=idle"; W.location.replace(url.toString()); return;
      }
      if (quiet >= st.warn) {
        if (!warned) {
          warned = true; idle.style.display = "grid";
          idle.querySelector("h3").textContent = T().idleTitle; idle.querySelector("p").textContent = T().idleBody;
          idle.querySelector("button").textContent = T().here;
        }
        const left = Math.max(0, Math.ceil(st.logout - quiet));
        idle.querySelector(".cd").textContent = Math.floor(left / 60) + ":" + String(left % 60).padStart(2, "0");
      }
    }, 1000);

    // ---------------------------------------------------------------- pet (drag and spring back)
    const pet = P.createElement("div"); pet.id = "sara-pet";
    pet.innerHTML = '<span class="tip"></span><svg class="bob" viewBox="0 0 64 78" width="100%" height="100%">' +
      '<line x1="32" y1="4" x2="32" y2="14" stroke="#0b3d91" stroke-width="3"/><circle cx="32" cy="5" r="4.5" fill="#0b3d91"/>' +
      '<rect x="8" y="14" width="48" height="38" rx="18" fill="#fff" stroke="#0b3d91" stroke-width="3.5"/>' +
      '<rect x="15" y="21" width="34" height="22" rx="10" fill="#0b2a66"/>' +
      '<path class="eye" d="M21 32 q3 -4 6 0" stroke="#7fd3ff" stroke-width="2.6" fill="none" stroke-linecap="round"/>' +
      '<path class="eye" d="M37 32 q3 -4 6 0" stroke="#7fd3ff" stroke-width="2.6" fill="none" stroke-linecap="round"/>' +
      '<path d="M27 37 q5 4 10 0" stroke="#7fd3ff" stroke-width="2.2" fill="none" stroke-linecap="round"/>' +
      '<rect x="3" y="26" width="6" height="14" rx="3" fill="#0b3d91"/><rect x="55" y="26" width="6" height="14" rx="3" fill="#0b3d91"/>' +
      '<path d="M18 52 h28 v10 q0 8 -14 8 q-14 0 -14 -8z" fill="#fff" stroke="#0b3d91" stroke-width="3"/>' +
      '<circle cx="32" cy="61" r="4.5" fill="#f5b400"/><path d="M14 70 q18 10 36 0" stroke="#f5b400" stroke-width="3" fill="none"/></svg>';
    P.body.appendChild(pet);
    let sx = 0, sy = 0, dragging = false;
    pet.addEventListener("pointerdown", (e) => {
      dragging = true; sx = e.clientX; sy = e.clientY; pet.classList.add("drag"); pet.setPointerCapture(e.pointerId); e.preventDefault();
    });
    pet.addEventListener("pointermove", (e) => {
      if (!dragging) return; pet.style.transform = `translate(${e.clientX - sx}px, ${e.clientY - sy}px)`;
    });
    function release() { if (!dragging) return; dragging = false; pet.classList.remove("drag"); pet.style.transform = "translate(0,0)"; }
    pet.addEventListener("pointerup", release); pet.addEventListener("pointercancel", release);

    // ---------------------------------------------------------------- money plant
    const plant = P.createElement("div"); plant.id = "sara-plant"; plant.setAttribute("role", "button");
    plant.innerHTML = '<span class="tip"></span><svg class="pl" viewBox="0 0 82 104">' +
      '<path d="M41 78 C40 60 42 46 40 30" stroke="#2e7d32" stroke-width="3" fill="none"/>' +
      '<path d="M41 62 C30 56 22 50 16 40" stroke="#2e7d32" stroke-width="2.5" fill="none"/>' +
      '<path d="M41 54 C52 48 60 42 66 32" stroke="#2e7d32" stroke-width="2.5" fill="none"/>' +
      '<path d="M40 40 C34 34 30 26 28 18" stroke="#2e7d32" stroke-width="2.2" fill="none"/>' +
      '<path d="M40 36 C46 30 52 24 56 16" stroke="#2e7d32" stroke-width="2.2" fill="none"/>' +
      '<g fill="#43a047"><ellipse cx="14" cy="38" rx="9" ry="6" transform="rotate(-30 14 38)"/>' +
      '<ellipse cx="68" cy="30" rx="9" ry="6" transform="rotate(30 68 30)"/><ellipse cx="27" cy="15" rx="8" ry="5.5" transform="rotate(-50 27 15)"/>' +
      '<ellipse cx="57" cy="13" rx="8" ry="5.5" transform="rotate(50 57 13)"/><ellipse cx="40" cy="27" rx="7" ry="5" transform="rotate(90 40 27)"/>' +
      '<ellipse cx="25" cy="50" rx="7" ry="4.5" transform="rotate(-20 25 50)"/><ellipse cx="56" cy="45" rx="7" ry="4.5" transform="rotate(20 56 45)"/></g>' +
      '<path d="M22 76 h38 l-5 26 h-28z" fill="#c8693a"/><rect x="19" y="72" width="44" height="8" rx="3" fill="#a9542c"/>' +
      '<text x="41" y="94" font-size="10" text-anchor="middle" fill="#ffe7c2" font-weight="700">৳</text></svg>';
    P.body.appendChild(plant);
    const spots = [[14, 38], [68, 30], [27, 15], [57, 13], [40, 25], [25, 50], [56, 45]];
    let notes = [], state = 0;
    const noteSvg = '<svg viewBox="0 0 30 16" width="30" height="16"><rect x="0.5" y="0.5" width="29" height="15" rx="2" fill="#7cc576" stroke="#2e7d32"/>' +
      '<circle cx="15" cy="8" r="4.5" fill="#e8f5e9" stroke="#2e7d32" stroke-width=".8"/><text x="15" y="10.6" font-size="7" text-anchor="middle" fill="#1b5e20" font-weight="700">৳</text></svg>';
    function grow() {
      const r = plant.getBoundingClientRect(), k = r.width / 82;
      spots.forEach(([x, y], i) => {
        const n = P.createElement("div"); n.className = "sara-note"; n.innerHTML = noteSvg;
        n.style.left = (r.left + x * k - 15) + "px"; n.style.top = (r.top + y * k - 8) + "px";
        n.style.setProperty("--r", ((i % 2 ? 1 : -1) * (8 + i * 3)) + "deg");
        P.body.appendChild(n); notes.push(n);
        setTimeout(() => n.classList.add("show"), 40 + i * 70);
      });
    }
    function blowAway() {
      const vw = W.innerWidth;
      notes.forEach((n, i) => {
        const dx = -(vw * (0.6 + Math.random() * 0.6)), dy = -(200 + Math.random() * 500), rot = (Math.random() * 720 - 360);
        setTimeout(() => {
          n.classList.add("fly");
          n.style.transform = `translate(${dx}px, ${dy}px) rotate(${rot}deg) scale(1)`;
        }, i * 90);
        setTimeout(() => n.remove(), 2300 + i * 90);
      });
      notes = [];
    }
    plant.addEventListener("click", () => {
      if (state === 0) { grow(); state = 1; } else { blowAway(); state = 0; }
    });

    function refresh() {
      const t = T();
      pet.querySelector(".tip").textContent = t.pet; plant.querySelector(".tip").textContent = t.plant;
      const m = P.getElementById("sara-mic"), v = P.getElementById("sara-voice");
      if (m) m.title = t.mic; if (v) v.title = t.voice;
    }
    W.SARA_REFRESH = refresh; refresh();
    setInterval(() => { addButtons(); speakNew(); }, 700);
  };
  const s = P.createElement("script"); s.id = "sara-extras"; s.textContent = "(" + code.toString() + ")();";
  P.body.appendChild(s);
})();
"""
