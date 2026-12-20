"""Browser-side extras, added to the page once by a tiny hidden frame:

- Voice typing (🎤): speak and the words are written into the message box (Web Speech API).
- Voice typing keeps listening and writes live into the box; you can still type and edit while it listens.
- Voice chat (〰) opens a pop-up with a talking money coin: you speak, SARA answers in text and aloud, then
  listens again. Voice commands (new chat, switch language, scroll, my files, log out, stop…) are done at once.
- Idle check: after 8 minutes without activity "Are you there?" is shown for 2 minutes; after 10 minutes
  the user is logged out (the page reloads with ?logout=idle and the session's data is gone).
- A small SARA pet that can be dragged with a mouse or a finger and springs back home.
- A money plant: tap once and taka notes grow on its branches; tap again and they blow away.

Nothing here reads or sends user data anywhere; speech recognition is done by the browser itself.
"""
import json

import config


def extras_html(lang: str, logged_in: bool, first_name: str = "", labels: dict | None = None) -> str:
    labels = labels or {}
    settings = {"lang": "bn-BD" if lang == "bn" else "en-IN", "loggedIn": bool(logged_in),
                "warn": config.IDLE_WARN_SECONDS, "logout": config.IDLE_LOGOUT_SECONDS,
                "text": TEXT["bn" if lang == "bn" else "en"], "all": TEXT, "first": first_name[:40],
                "filesLabel": labels.get("files", "My files"), "mbLabel": labels.get("mb", "Minimum balance"),
                "chatLabel": labels.get("chat", "Chat")}
    data = json.dumps(settings, ensure_ascii=False).replace("</", "<\\/")
    return "<!doctype html><html><body><script>" + SCRIPT.replace("__SETTINGS__", data) + "</script></body></html>"


TEXT = {
    "en": {"mic": "Voice typing: speak and your words appear in the box", "voice": "Voice chat with SARA",
           "listening": "Listening… speak now. Tap the mic again to stop.",
           "nosupport": "Voice works in Chrome, Edge or Safari. Please type your question.",
           "insecure": "The browser only allows the microphone on a secure page. Open SARA at http://localhost:8501 "
                       "on this computer, or use https.",
           "denied": "The microphone is blocked. Click the lock or mic icon in the address bar, choose Allow for "
                     "Microphone, then try again.",
           "nomic": "No microphone was found. Please connect one and try again.",
           "network": "Voice recognition needs an internet connection (Chrome and Edge use an online speech service).",
           "nolang": "This browser cannot recognise that language. Try Chrome, or switch to English.",
           "idleTitle": "Are you there?", "idleBody": "Do you have any more questions? For your safety you will be "
           "logged out soon if there is no activity.", "here": "I'm here", "pet": "Drag me!",
           "plant": "Tap the money plant",
           "vcTitle": "Voice chat with SARA", "vcListening": "Listening… go ahead", "vcThinking": "Finding your answer…",
           "vcSpeaking": "SARA is speaking · tap the coin to interrupt", "vcIdle": "Paused · tap the coin to talk", "vcSleeping": "Sleeping · say “Hey SARA” to wake me",
           "vcWake": "Yes, I'm here. How can I help you?",
           "vcHint": "Ask any banking question, or say: \"new chat\", \"switch to Bangla\", \"repeat\", "
                     "\"scroll down\", \"my files\", \"log out\", \"stop\".",
           "vcMute": "Pause mic", "vcUnmute": "Resume mic", "vcEnd": "End voice chat", "you": "You",
           "vcHello": "Hi {name}, this is SARA. I'm listening. How can I help you?",
           "vcMore": "The full details are in the chat.",
           "vcSlow": "That is taking too long. Please ask again, or type your question.",
           "cmdBye": "Okay, ending voice chat. Goodbye!", "cmdNew": "Done. I started a new chat.",
           "cmdLogout": "Logging you out. Goodbye!", "cmdEnglish": "Okay, I'll speak English now.",
           "cmdBangla": "ঠিক আছে, এখন থেকে বাংলায় বলছি।", "cmdDone": "Done.",
           "cmdFiles": "Your files are in the left menu under My files.",
           "cmdUpload": "For your safety I can't open the file picker by voice. Tap the attach button in the message "
                        "box to choose a file.",
           "cmdCall": "Calling the Sonali Bank helpline, 16639.", "cmdNothing": "I haven't said anything yet."},
    "bn": {"mic": "ভয়েস টাইপিং: বলুন, লেখা বক্সে চলে আসবে", "voice": "সারার সাথে ভয়েস চ্যাট",
           "listening": "শুনছি… এখন বলুন। থামাতে আবার মাইকে চাপ দিন।",
           "nosupport": "ভয়েস Chrome, Edge বা Safari-তে কাজ করে। অনুগ্রহ করে লিখে প্রশ্ন করুন।",
           "insecure": "নিরাপদ পেজ ছাড়া ব্রাউজার মাইক্রোফোন চালু করে না। এই কম্পিউটারে http://localhost:8501 খুলুন।",
           "denied": "মাইক্রোফোন বন্ধ আছে। ঠিকানা বারের তালা/মাইক আইকনে চাপ দিয়ে Microphone: Allow দিন, তারপর আবার চেষ্টা করুন।",
           "nomic": "কোনো মাইক্রোফোন পাওয়া যায়নি। মাইক লাগিয়ে আবার চেষ্টা করুন।",
           "network": "ভয়েস বুঝতে ইন্টারনেট সংযোগ লাগে (Chrome ও Edge অনলাইন স্পিচ সার্ভিস ব্যবহার করে)।",
           "nolang": "এই ব্রাউজার বাংলা ভয়েস বোঝে না। Chrome ব্যবহার করুন বা ইংরেজিতে বলুন।",
           "idleTitle": "আপনি কি আছেন?", "idleBody": "আর কোনো প্রশ্ন আছে কি? নিরাপত্তার জন্য কিছুক্ষণ কোনো কাজ না হলে "
           "আপনাকে লগ আউট করা হবে।", "here": "আমি আছি", "pet": "আমাকে টেনে সরান!", "plant": "মানি প্ল্যান্টে চাপ দিন",
           "vcTitle": "সারার সাথে ভয়েস চ্যাট", "vcListening": "শুনছি… বলুন", "vcThinking": "উত্তর খুঁজছি…",
           "vcSpeaking": "সারা বলছে · থামাতে কয়েনে চাপ দিন", "vcIdle": "বিরতি · কথা বলতে কয়েনে চাপ দিন", "vcSleeping": "ঘুমিয়ে আছি · জাগাতে বলুন “হেই সারা”",
           "vcWake": "জি, আমি আছি। বলুন, কীভাবে সাহায্য করতে পারি?",
           "vcHint": "ব্যাংকিং প্রশ্ন করুন, অথবা বলুন: \"নতুন চ্যাট\", \"ইংরেজিতে বলো\", \"আবার বলো\", "
                     "\"আমার ফাইল\", \"লগ আউট\", \"বন্ধ করো\"।",
           "vcMute": "মাইক বিরতি", "vcUnmute": "মাইক চালু", "vcEnd": "ভয়েস চ্যাট শেষ", "you": "আপনি",
           "vcHello": "হ্যালো {name}, আমি সারা। বলুন, কীভাবে সাহায্য করতে পারি?",
           "vcMore": "বিস্তারিত চ্যাটে দেখুন।",
           "vcSlow": "অনেক সময় লাগছে। আবার জিজ্ঞেস করুন বা লিখে পাঠান।",
           "cmdBye": "ঠিক আছে, ভয়েস চ্যাট বন্ধ করছি। বিদায়!", "cmdNew": "নতুন চ্যাট শুরু করেছি।",
           "cmdLogout": "লগ আউট করছি। বিদায়!", "cmdEnglish": "Okay, I'll speak English now.",
           "cmdBangla": "ঠিক আছে, এখন থেকে বাংলায় বলছি।", "cmdDone": "হয়ে গেছে।",
           "cmdFiles": "আপনার ফাইলগুলো বাম পাশের মেনুতে 'আমার ফাইল'-এ আছে।",
           "cmdUpload": "নিরাপত্তার জন্য ভয়েস দিয়ে ফাইল বাছাই খোলা যায় না। মেসেজ বক্সের সংযুক্ত বোতামে চাপ দিন।",
           "cmdCall": "সোনালী ব্যাংক হেল্পলাইন ১৬৬৩৯-এ কল করছি।", "cmdNothing": "এখনো কিছু বলিনি।"},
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
    .sara-chip{position:fixed;left:50%;bottom:104px;transform:translateX(-50%);background:#fff;color:#0b3d91;
      border:1px solid #c9d6f2;padding:7px 14px;border-radius:999px;font-size:13.5px;z-index:99998;
      box-shadow:0 6px 18px rgba(11,61,145,.15);display:flex;align-items:center;gap:8px;max-width:92vw}
    .sara-chip .dot{width:9px;height:9px;border-radius:50%;background:#e53935;animation:saraPulse 1.2s infinite;flex:none}
    #sara-vc{position:fixed;inset:0;background:rgba(6,22,52,.55);display:none;place-items:center;z-index:100001;
      backdrop-filter:blur(3px);-webkit-backdrop-filter:blur(3px)}
    #sara-vc .vc-box{position:relative;background:linear-gradient(180deg,#0b3d91 0%,#082a66 100%);color:#fff;border-radius:22px;
      width:min(430px,94vw);max-height:90vh;display:flex;flex-direction:column;align-items:center;padding:18px 18px 14px;
      box-shadow:0 24px 60px rgba(0,0,0,.35);font-family:inherit;box-sizing:border-box}
    #sara-vc .vc-x{position:absolute;top:8px;right:10px;background:transparent;border:none;color:#fff;font-size:26px;
      cursor:pointer;line-height:1;width:36px;height:36px;border-radius:50%}
    #sara-vc .vc-x:hover{background:rgba(255,255,255,.12)}
    #sara-vc .vc-title{font-weight:700;font-size:16px;letter-spacing:.3px;margin-bottom:6px}
    #sara-vc .vc-coin{position:relative;width:132px;height:132px;margin:10px 0 6px;cursor:pointer;outline:none;flex:none}
    #sara-vc .vc-coin svg{position:relative;width:100%;height:100%;z-index:2;filter:drop-shadow(0 8px 14px rgba(0,0,0,.35))}
    #sara-vc .vc-coin i{position:absolute;inset:0;border-radius:50%;border:3px solid rgba(245,180,0,.65);opacity:0;z-index:1}
    #sara-vc.st-listening .vc-coin i{animation:saraRing 1.8s ease-out infinite}
    #sara-vc.st-listening .vc-coin i:nth-child(2){animation-delay:.6s}#sara-vc.st-listening .vc-coin i:nth-child(3){animation-delay:1.2s}
    #sara-vc.st-thinking .vc-coin svg{animation:saraFlip 1.3s linear infinite}
    #sara-vc.st-speaking .vc-coin svg{animation:saraTalk .5s ease-in-out infinite alternate}
    #sara-vc.st-speaking .mouth rect{animation:saraMouth .22s ease-in-out infinite alternate;transform-origin:50px 76px}
    #sara-vc.st-idle .vc-coin svg,#sara-vc.st-sleeping .vc-coin svg{opacity:.8}
    @keyframes saraRing{0%{transform:scale(1);opacity:.9}100%{transform:scale(1.65);opacity:0}}
    @keyframes saraFlip{0%{transform:rotateY(0)}100%{transform:rotateY(360deg)}}
    @keyframes saraTalk{0%{transform:scale(1)}100%{transform:scale(1.06) translateY(-3px)}}
    @keyframes saraMouth{0%{transform:scaleY(1)}100%{transform:scaleY(2.6)}}
    #sara-vc .vc-status{font-size:14px;color:#ffe08a;min-height:20px;margin-bottom:8px;text-align:center}
    #sara-vc .vc-log{width:100%;flex:1 1 auto;min-height:60px;max-height:34vh;overflow-y:auto;background:rgba(255,255,255,.08);
      border-radius:14px;padding:8px 10px;box-sizing:border-box;display:flex;flex-direction:column;gap:6px}
    #sara-vc .vc-msg{font-size:14px;line-height:1.4;padding:6px 10px;border-radius:12px;max-width:88%;word-wrap:break-word;white-space:pre-line}
    #sara-vc .vc-msg b{display:block;font-size:11px;opacity:.75;margin-bottom:1px}
    #sara-vc .vc-msg.you{align-self:flex-end;background:#fff;color:#0b2a66}
    #sara-vc .vc-msg.sara{align-self:flex-start;background:rgba(255,255,255,.16);color:#fff}
    #sara-vc .vc-msg.sys{align-self:center;background:transparent;color:#ffe08a;font-size:12.5px;text-align:center}
    #sara-vc .vc-hint{font-size:11.5px;opacity:.75;text-align:center;margin:8px 4px 10px}
    #sara-vc .vc-actions{display:flex;gap:10px;flex-wrap:wrap;justify-content:center}
    #sara-vc .vc-actions button{border:none;border-radius:999px;padding:9px 18px;font-size:14px;cursor:pointer;font-family:inherit}
    #sara-vc .vc-mute{background:rgba(255,255,255,.16);color:#fff}#sara-vc .vc-end{background:#e53935;color:#fff}
    @media (max-width:420px){#sara-vc .vc-coin{width:96px;height:96px}#sara-vc .vc-box{padding:14px 12px 10px}
      #sara-vc .vc-hint{display:none}}
    @media (max-height:420px){#sara-vc .vc-coin{width:70px;height:70px;margin:4px 0}#sara-vc .vc-log{max-height:28vh}
      #sara-vc .vc-hint{display:none}}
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

    // ---------------------------------------------------------------- voice (shared)
    const Rec = W.SpeechRecognition || W.webkitSpeechRecognition;
    const synth = W.speechSynthesis || null;
    const TT = (code) => W.SARA_SETTINGS.all[code && code.startsWith("bn") ? "bn" : "en"];
    let micOk = false;
    function voiceProblem() {
      if (!Rec) return T().nosupport;
      if (!W.isSecureContext) return T().insecure;
      return null;
    }
    async function askMic() {                     // ask for the microphone once, with a clear message if it fails
      if (micOk) return true;
      if (!navigator.mediaDevices || !navigator.mediaDevices.getUserMedia) { micOk = true; return true; }
      try {
        const s = await navigator.mediaDevices.getUserMedia({ audio: true });
        s.getTracks().forEach(t => t.stop()); micOk = true; return true;
      } catch (e) {
        toast(e && e.name === "NotFoundError" ? T().nomic : T().denied, 7000); return false;
      }
    }
    function errText(code) {
      return { "not-allowed": T().denied, "service-not-allowed": T().denied, "network": T().network,
               "audio-capture": T().nomic, "language-not-supported": T().nolang }[code] || null;
    }
    const micSvg = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round"><rect x="9" y="2" width="6" height="12" rx="3"/><path d="M5 10a7 7 0 0 0 14 0M12 17v4"/></svg>';
    const waveSvg = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round"><path d="M4 10v4M8 6v12M12 9v6M16 4v16M20 10v4"/></svg>';

    // ---------------------------------------------------------------- voice typing (live, editable)
    const dict = { on: false, rec: null, interim: "", starts: [] };
    function joinText(a, b) {
      b = (b || "").replace(/^\s+/, ""); if (!b) return a;
      return (!a || /\s$/.test(a)) ? a + b : a + " " + b;
    }
    function putSpeech(fin, inter) {
      const ta = textarea(); if (!ta) return;
      let v = ta.value;
      if (dict.interim && v.endsWith(dict.interim)) v = v.slice(0, v.length - dict.interim.length);
      v = joinText(v, fin.trim());
      const shown = joinText(v, inter.trim());
      dict.interim = shown.slice(v.length);
      setText(shown);
    }
    function dictRun() {
      const now = Date.now(); dict.starts = dict.starts.filter(t => now - t < 4000); dict.starts.push(now);
      if (dict.starts.length > 6) { dictStop(); return; }          // the browser keeps refusing: stop instead of looping
      const r = new Rec(); r.lang = W.SARA_SETTINGS.lang; r.continuous = true; r.interimResults = true; r.maxAlternatives = 1;
      r.onresult = (e) => {
        let fin = "", inter = "";
        for (let i = e.resultIndex; i < e.results.length; i++) {
          if (e.results[i].isFinal) fin += e.results[i][0].transcript; else inter += e.results[i][0].transcript;
        }
        putSpeech(fin, inter);
      };
      r.onerror = (e) => { const m = errText(e.error); if (m) { toast(m, 7000); dict.on = false; } };
      r.onend = () => { dict.rec = null; if (dict.on) setTimeout(() => { if (dict.on && !dict.rec) dictRun(); }, 120); else dictStop(); };
      dict.rec = r;
      try { r.start(); } catch (e) { dict.rec = null; dict.on = false; dictStop(); }
    }
    async function dictStart() {
      const p = voiceProblem(); if (p) { toast(p, 7000); return; }
      if (vc.open) vcClose();
      if (!(await askMic())) return;
      dict.on = true; dict.interim = ""; dict.starts = []; dictRun(); refreshButtons();
      chip(T().listening);
      const ta = textarea(); if (ta) ta.focus();
    }
    function dictStop() {
      dict.on = false;
      if (dict.rec) { const r = dict.rec; dict.rec = null; r.onend = null; try { r.stop(); } catch (e) {} }
      dict.interim = ""; chip(null); refreshButtons();
    }
    let chipEl = null;
    function chip(msg) {
      if (!msg) { if (chipEl) chipEl.remove(); chipEl = null; return; }
      if (!chipEl) { chipEl = P.createElement("div"); chipEl.className = "sara-chip"; P.body.appendChild(chipEl); }
      chipEl.innerHTML = '<span class="dot"></span>'; chipEl.appendChild(P.createTextNode(msg));
    }

    // ---------------------------------------------------------------- voice chat pop-up
    const vc = { open: false, rec: null, state: "idle", seen: new Set(), waiting: false, askedAt: 0,
                 last: "", muted: false, empties: 0, sleeping: false, speakId: 0, lang: null, fatal: false };
    let vcEl = null;
    function vcLang() { return vc.lang || W.SARA_SETTINGS.lang; }
    function vcBuild() {
      if (vcEl) return vcEl;
      vcEl = P.createElement("div"); vcEl.id = "sara-vc"; vcEl.setAttribute("role", "dialog"); vcEl.setAttribute("aria-modal", "true");
      vcEl.innerHTML = '<div class="vc-box"><button type="button" class="vc-x" aria-label="Close">×</button>' +
        '<div class="vc-title"></div><div class="vc-coin" role="button" tabindex="0"><i></i><i></i><i></i>' +
        '<svg viewBox="0 0 100 100"><defs><radialGradient id="saraGold" cx="35%" cy="30%" r="75%"><stop offset="0" stop-color="#fff3b0"/>' +
        '<stop offset=".55" stop-color="#f5b400"/><stop offset="1" stop-color="#b07800"/></radialGradient></defs>' +
        '<circle cx="50" cy="50" r="46" fill="url(#saraGold)" stroke="#8a5d00" stroke-width="3"/>' +
        '<circle cx="50" cy="50" r="37" fill="none" stroke="#fff6cc" stroke-width="2" stroke-dasharray="3 4"/>' +
        '<text x="50" y="67" font-size="48" text-anchor="middle" fill="#6b4700" font-weight="700">৳</text>' +
        '<g class="mouth"><rect x="38" y="74" width="24" height="5" rx="2.5" fill="#6b4700"/></g></svg></div>' +
        '<div class="vc-status" aria-live="polite"></div><div class="vc-log" aria-live="polite"></div><div class="vc-hint"></div>' +
        '<div class="vc-actions"><button type="button" class="vc-mute"></button><button type="button" class="vc-end"></button></div></div>';
      P.body.appendChild(vcEl);
      vcEl.querySelector(".vc-x").onclick = vcClose;
      vcEl.querySelector(".vc-end").onclick = vcClose;
      vcEl.querySelector(".vc-mute").onclick = () => {
        vc.muted = !vc.muted;
        if (vc.muted) { vcStopRec(); stopSpeaking(); setState("idle"); } else vcListen();
        vcLabels();
      };
      const coin = vcEl.querySelector(".vc-coin");
      const tap = () => {                         // tap the coin: interrupt SARA, or start / stop listening
        if (vc.state === "speaking") { stopSpeaking(); vc.muted = false; vcListen(); }
        else if (vc.state === "listening") { vcStopRec(); setState("idle"); }
        else { vc.muted = false; vc.empties = 0; vc.sleeping = false; vcListen(); }
        vcLabels();
      };
      coin.onclick = tap; coin.onkeydown = (e) => { if (e.key === "Enter" || e.key === " ") { e.preventDefault(); tap(); } };
      P.addEventListener("keydown", (e) => { if (e.key === "Escape" && vc.open) vcClose(); });
      return vcEl;
    }
    function vcLabels() {
      if (!vcEl) return; const t = TT(vcLang());
      vcEl.querySelector(".vc-title").textContent = t.vcTitle;
      vcEl.querySelector(".vc-hint").textContent = t.vcHint;
      vcEl.querySelector(".vc-mute").textContent = vc.muted ? t.vcUnmute : t.vcMute;
      vcEl.querySelector(".vc-end").textContent = t.vcEnd;
      vcEl.querySelector(".vc-x").setAttribute("aria-label", t.vcEnd);
      vcEl.querySelector(".vc-status").textContent = { listening: t.vcListening, thinking: t.vcThinking,
        speaking: t.vcSpeaking, idle: t.vcIdle, sleeping: t.vcSleeping }[vc.state];
    }
    function setState(s) { vc.state = s; if (vcEl) { vcEl.className = "st-" + s; vcLabels(); } }
    function addLine(who, text) {
      const log = vcBuild().querySelector(".vc-log");
      const row = P.createElement("div"); row.className = "vc-msg " + who;
      const b = P.createElement("b"); b.textContent = who === "you" ? TT(vcLang()).you : who === "sara" ? "SARA" : "";
      const s = P.createElement("span"); s.textContent = text;
      if (who !== "sys") row.appendChild(b); row.appendChild(s); log.appendChild(row);
      while (log.children.length > 60) log.firstChild.remove();
      log.scrollTop = log.scrollHeight;
      return s;
    }
    function markSeen() { P.querySelectorAll(".sara-say").forEach(m => vc.seen.add(m.dataset.key)); }
    async function vcOpen() {
      const p = voiceProblem(); if (p) { toast(p, 7000); return; }
      dictStop();
      if (!(await askMic())) return;
      vcBuild(); markSeen(); vc.open = true; vc.muted = false; vc.empties = 0; vc.sleeping = false; vc.lang = null;
      vcEl.style.display = "grid"; refreshButtons();
      const lg = vcEl.querySelector(".vc-log"); setTimeout(() => { lg.scrollTop = lg.scrollHeight; }, 50);
      if (!vcEl.querySelector(".vc-log").children.length) {
        const hello = TT(vcLang()).vcHello.replace("{name}", W.SARA_SETTINGS.first || "");
        addLine("sara", hello); speak(hello, vcListen);
      } else vcListen();
    }
    function vcClose() {
      vc.open = false; vc.waiting = false;
      vcStopRec(); stopSpeaking(); setState("idle");
      if (vcEl) vcEl.style.display = "none";
      refreshButtons();
    }
    function vcStopRec() { if (vc.rec) { const r = vc.rec; vc.rec = null; r.onend = null; r.onresult = null; r.onerror = null; try { r.abort ? r.abort() : r.stop(); } catch (e) {} } }
    function vcListen() {
      if (!vc.open || vc.muted) { setState("idle"); return; }
      vcStopRec(); setState(vc.sleeping ? "sleeping" : "listening");
      const r = new Rec(); r.lang = vcLang(); r.continuous = false; r.interimResults = true; r.maxAlternatives = 1;
      listenWith(r, false);
    }
    // ------------------------------------------------ barge-in: talk while SARA speaks and she stops at once
    const words = (t) => (t || "").toLowerCase().replace(/[^\p{L}\p{N}\s]/gu, " ").split(/\s+/).filter(Boolean);
    function isEcho(heard, spoken) {             // the microphone hearing SARA's own voice is not the user talking
      const h = words(heard), s = new Set(words(spoken)); if (!h.length) return true;
      return h.filter(w => s.has(w)).length / h.length >= 0.6;
    }
    function startBarge(spokenText) {
      if (!vc.open || vc.muted || !Rec) return;
      vcStopRec();
      const r = new Rec(); r.lang = vcLang(); r.continuous = true; r.interimResults = true; r.maxAlternatives = 1;
      r.onresult = (e) => {
        let heard = "";
        for (let i = 0; i < e.results.length; i++) heard += e.results[i][0].transcript + " ";
        if (heard.trim().length < 2) return;
        let from = 0;                                // skip the parts that were only SARA's own voice
        while (from < e.results.length && isEcho(e.results[from][0].transcript, spokenText)) from++;
        if (from >= e.results.length) return;
        stopSpeaking(); setState("listening");       // the user is talking: stop at once and keep listening
        listenWith(r, from); r.onresult(e);
      };
      r.onerror = () => {}; r.onend = () => { if (vc.rec === r) vc.rec = null; };
      vc.rec = r;
      try { r.start(); } catch (e) { vc.rec = null; }
    }
    function listenWith(r, from) {               // from = false: a new turn; a number: barge-in, skip echo results
      const barged = from !== false;
      let fin = "", inter = "", line = null, quiet = null;
      r.onresult = (e) => {
        inter = ""; fin = "";
        for (let i = barged ? from : 0; i < e.results.length; i++) {
          if (e.results[i].isFinal) fin += e.results[i][0].transcript + " "; else inter += e.results[i][0].transcript;
        }
        const text = (fin + " " + inter).replace(/\s+/g, " ").trim();
        if (text) { if (!line) line = addLine("you", ""); line.textContent = text; }
        if (barged) {                              // continuous mode: answer as soon as the user pauses
          clearTimeout(quiet);
          if (fin.trim() && !inter.trim()) quiet = setTimeout(() => { try { r.stop(); } catch (x) {} }, 350);
          else quiet = setTimeout(() => { try { r.stop(); } catch (x) {} }, 1800);
        }
      };
      r.onerror = (e) => { const m = errText(e.error); if (m) { vc.fatal = true; addLine("sys", m); } };
      r.onend = () => {
        if (vc.rec !== r) return; vc.rec = null;
        if (!vc.open) return;
        clearTimeout(quiet);
        const said = (fin || (barged ? inter : "")).replace(/\s+/g, " ").trim();
        if (said && vc.sleeping && !WAKE.test(said)) {            // asleep: only "Hey SARA" wakes her up
          if (line) line.parentNode.remove(); setTimeout(() => { if (vc.open && !vc.rec) vcListen(); }, 150); return;
        }
        if (said) { vc.empties = 0; vc.sleeping = false; if (line) line.textContent = said; else addLine("you", said); handle(said); return; }
        if (line) line.parentNode.remove();
        if (vc.sleeping) { setTimeout(() => { if (vc.open && !vc.rec) vcListen(); }, 250); return; }
        if (vc.fatal) { vc.fatal = false; vc.muted = true; setState("idle"); vcLabels(); return; }
        if (++vc.empties >= 6) { vc.sleeping = true; setState("sleeping"); setTimeout(vcListen, 250); return; }  // a minute of silence: sleep until "Hey SARA"
        setTimeout(() => { if (vc.open && !vc.rec && vc.state === "listening") vcListen(); }, 150);
      };
      if (barged) { vc.rec = r; return; }        // already listening
      vc.rec = r;
      try { r.start(); } catch (e) { vc.rec = null; setState("idle"); }
    }
    // A soft female voice with an Indian / South Asian accent when the browser has one (Edge: Neerja, Tanishaa,
    // Nabanita; Chrome: Google English (India)), otherwise the best female voice for the language.
    const SOFT_FEMALE = /neerja|swara|heera|kavya|aashi|ananya|tanishaa|nabanita|female|woman|zira|aria|jenny|google/i;
    function pickVoice(lang) {
      if (!synth) return null; const vs = synth.getVoices() || []; const two = lang.slice(0, 2).toLowerCase();
      const code = (v) => (v.lang || "").toLowerCase().replace("_", "-");
      const score = (v) => {
        let n = 0; const c = code(v);
        if (two === "en" && c === "en-in") n += 50;
        if (two === "bn" && (c === "bn-in" || c === "bn-bd")) n += 50;
        if (/india|ভারত/i.test(v.name)) n += 20;
        if (SOFT_FEMALE.test(v.name)) n += 15;
        if (/natural|online|neural/i.test(v.name)) n += 10;
        if (/\bmale\b|ravi|prabhat|hemant|bashkar|pradeep/i.test(v.name)) n -= 40;
        return n;
      };
      const same = vs.filter(v => code(v).startsWith(two)).sort((a, b) => score(b) - score(a));
      return same[0] || null;
    }
    function stopSpeaking() { vc.speakId++; if (synth) synth.cancel(); }
    function speak(text, then) {
      const id = ++vc.speakId; const lang = vcLang();
      if (!synth || !text) { then && then(); return; }
      synth.cancel(); setState("speaking");
      if (then === vcListen) startBarge(text);    // listen while speaking, so the user can interrupt
      const parts = (text.match(/[^.!?।\n]+[.!?।]*/g) || [text]).map(s => s.trim()).filter(Boolean);
      const voice = pickVoice(lang); let i = 0;
      const next = () => {
        if (id !== vc.speakId || !vc.open) return;
        if (i >= parts.length) { then && then(); return; }
        const u = new SpeechSynthesisUtterance(parts[i++]); u.lang = voice ? voice.lang : lang; if (voice) u.voice = voice;
        u.rate = 0.97; u.pitch = 1.08; u.volume = 0.95;               // soft and calm
        let done = false; const fin = () => { if (!done) { done = true; next(); } };
        u.onend = fin; u.onerror = fin;
        setTimeout(fin, 1500 + parts[i - 1].length * 110);      // some browsers forget to say "finished"
        synth.speak(u);
      };
      next();
    }
    const VOICE_MARK = "\u2063";                  // invisible: "this question came from voice chat"
    function shorten(text) {
      const t = TT(vcLang()); if (text.length <= 260) return text;
      let cut = text.slice(0, 260); const end = Math.max(cut.lastIndexOf(". "), cut.lastIndexOf("। "), cut.lastIndexOf("\n"));
      if (end > 60) cut = cut.slice(0, end + 1);
      return cut.trim() + " " + t.vcMore;
    }
    function ask(q) {
      markSeen(); vc.waiting = true; vc.askedAt = Date.now(); setState("thinking");
      setText(VOICE_MARK + q); submitSoon();      // the mark asks the server for a fast, short voice answer
    }
    function vcPoll() {
      if (!vc.open || !vc.waiting) return;
      const marks = [...P.querySelectorAll(".sara-say")].filter(m => !vc.seen.has(m.dataset.key));
      if (!marks.length) {
        if (Date.now() - vc.askedAt > 95000) { vc.waiting = false; addLine("sys", TT(vcLang()).vcSlow); vcListen(); }
        return;
      }
      markSeen(); vc.waiting = false;
      const said = marks[marks.length - 1].dataset.say || "";
      vc.last = said; addLine("sara", said); speak(shorten(said), vcListen);
    }
    function submitSoon(tries) {
      tries = tries || 0;
      const b = P.querySelector('[data-testid="stChatInputSubmitButton"]');
      if (b && !b.disabled) { b.click(); return; }
      if (tries < 20) setTimeout(() => submitSoon(tries + 1), 60);
    }
    // ------------------------------------------------ voice commands
    function clickKey(key, text) {
      const scope = P.querySelector(".st-key-" + key); if (!scope) return false;
      const btns = [...scope.querySelectorAll("button")];
      const b = text ? btns.find(x => x.textContent.trim() === text) : btns[0];
      if (b) { b.click(); return true; } return false;
    }
    function clickText(sel, text) {
      const b = [...P.querySelectorAll(sel)].find(x => x.textContent.includes(text)); if (b) { b.click(); return true; } return false;
    }
    function scrollMain(where) {
      const m = P.querySelector('[data-testid="stMain"]') || P.scrollingElement;
      const h = (m.clientHeight || W.innerHeight) * 0.8;
      const top = where === "up" ? m.scrollTop - h : where === "down" ? m.scrollTop + h : where === "top" ? 0 : m.scrollHeight;
      m.scrollTo({ top, behavior: "smooth" }); W.scrollTo({ top: where === "top" ? 0 : where === "bottom" ? P.body.scrollHeight : W.scrollY + (where === "up" ? -h : h), behavior: "smooth" });
    }
    function reply(text, then) { addLine("sara", text); speak(text, then || vcListen); }
    function command(said) {
      const t = said.toLowerCase().replace(/[.!?,।]/g, " ").replace(/\s+/g, " ").trim();
      const L = (code) => TT(code || vcLang());
      if (/^(ok(ay)? )?(please )?(stop|close|exit|end|quit|bye|goodbye|good bye|that's all|thats all|that is all)( the)?( voice)?( chat| mode| it| now| please| sara| thanks| thank you)*$/.test(t)
          || /(ভয়েস চ্যাট বন্ধ|বন্ধ কর|বিদায়|আর কিছু না)/.test(t))
        return () => reply(L().cmdBye, vcClose);
      if (/(new|fresh|another|clear( the)?) (chat|conversation)|start (a )?new chat|নতুন চ্যাট|চ্যাট মুছ/.test(t))
        return () => { clickKey("new_chat"); markSeen(); setTimeout(markSeen, 1500); reply(L().cmdNew); };
      if (/\b(log ?out|sign ?out|log me out)\b|লগ ?আউট/.test(t))
        return () => reply(L().cmdLogout, () => { vcClose(); clickKey("logout"); });
      if (/(switch|change|speak|talk|answer|reply|go)( to| in)? (bangla|bengali|bangali)|^(bangla|bengali)( please)?$|বাংলায় (বল|কথা)|^বাংলা$/.test(t))
        return () => { vc.lang = "bn-BD"; clickKey("lang_switch_in", "বাংলা"); reply(L("bn").cmdBangla); };
      if (/(switch|change|speak|talk|answer|reply|go)( to| in)? english|^english( please)?$|ইংরেজি(তে)? (বল|কথা)|ইংলিশে/.test(t))
        return () => { vc.lang = "en-IN"; clickKey("lang_switch_in", "English"); reply(L("en").cmdEnglish); };
      if (/(scroll|go|move) (up|down|to the top|to the bottom|top|bottom)|উপরে যাও|নিচে যাও/.test(t)) {
        const w = /top|উপরে/.test(t) && !/up\b/.test(t) ? "top" : /bottom/.test(t) ? "bottom" : /up|উপরে/.test(t) ? "up" : "down";
        return () => { scrollMain(w); reply(L().cmdDone); };
      }
      if (/(open|show|see)( me)? my (files|photos|documents|uploads)|my files|আমার ফাইল/.test(t))
        return () => { clickText('[data-testid="stSidebar"] summary', W.SARA_SETTINGS.filesLabel); reply(L().cmdFiles); };
      if (/(upload|attach|send) (a |my |an )?(file|photo|picture|image|document|pdf)|ফাইল (আপলোড|দাও|পাঠা)/.test(t))
        return () => reply(L().cmdUpload);
      if (/(minimum balance) (page|section|table|tab)|(open|show)( me)? (the )?minimum balance|সর্বনিম্ন জমা (পেজ|দেখাও)/.test(t))
        return () => { clickText("button", W.SARA_SETTINGS.mbLabel); reply(L().cmdDone); };
      if (/(back to|open|show) (the )?chat$|চ্যাটে ফিরে/.test(t))
        return () => { clickText("button", W.SARA_SETTINGS.chatLabel); reply(L().cmdDone); };
      if (/\b(call|phone|dial|ring)\b.*(helpline|call cent(er|re)|customer care|bank|16639|sonali)|কল কর/.test(t))
        return () => reply(L().cmdCall, () => { W.location.href = "tel:16639"; vcListen(); });
      if (/^(repeat|say (that|it) again|again|repeat (that|it|please)|one more time|আবার বল(ুন)?)( please)?$/.test(t))
        return () => { if (vc.last) speak(shorten(vc.last), vcListen); else reply(L().cmdNothing); };
      if (/^(stop talking|be quiet|quiet|silence|shut up|থামো|চুপ কর)( please)?$/.test(t))
        return () => { stopSpeaking(); vcListen(); };
      if (/^(type it|write it|put it in the box)/.test(t)) return () => { vcClose(); };
      return null;
    }
    // "SARA", "Hey SARA", "Hi Sara" wake her up; "Hey SARA, what is ..." asks the rest at once.
    const WAKE = /^\s*((hey|hi|hello|ok|okay|hay|he|হেই|হাই|হ্যালো|ওকে)[\s,]+)?(sara|sarah|shara|sera|সারা)(?=$|[\s,!.?।])[\s,!.?।]*/i;
    function handle(said) {
      const woke = WAKE.test(said); const rest = said.replace(WAKE, "").trim();
      if (woke && !rest) { reply(TT(vcLang()).vcWake); return; }
      said = rest || said;
      const c = command(said); if (c) c(); else ask(said);
    }

    function refreshButtons() {
      const m = P.getElementById("sara-mic"), v = P.getElementById("sara-voice");
      if (m) { m.classList.toggle("on", dict.on); m.setAttribute("aria-pressed", dict.on ? "true" : "false"); }
      if (v) { v.classList.toggle("on", vc.open); v.setAttribute("aria-pressed", vc.open ? "true" : "false"); }
    }
    function addButtons() {
      const box = P.querySelector('[data-testid="stChatInput"]');
      if (!box || P.getElementById("sara-mic")) return;
      box.style.position = "relative";
      const ta = textarea(); if (ta) ta.style.paddingRight = "120px";
      const mic = P.createElement("button"); mic.id = "sara-mic"; mic.type = "button"; mic.className = "sara-vbtn";
      mic.innerHTML = micSvg; mic.style.right = "92px";
      mic.onclick = () => { if (dict.on) dictStop(); else dictStart(); };
      const voice = P.createElement("button"); voice.id = "sara-voice"; voice.type = "button"; voice.className = "sara-vbtn";
      voice.innerHTML = waveSvg; voice.style.right = "54px";
      voice.onclick = () => { if (vc.open) vcClose(); else vcOpen(); };
      box.appendChild(mic); box.appendChild(voice); labelButtons(); refreshButtons();
    }
    function labelButtons() {
      const m = P.getElementById("sara-mic"), v = P.getElementById("sara-voice");
      if (m) { m.title = T().mic; m.setAttribute("aria-label", T().mic); }
      if (v) { v.title = T().voice; v.setAttribute("aria-label", T().voice); }
    }
    // Typing in the box while dictating is fine; sending a message clears what we track.
    P.addEventListener("keydown", (e) => { if (dict.on && e.key === "Enter" && !e.shiftKey) dict.interim = ""; }, true);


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
      labelButtons(); vcLabels();
      if (!W.SARA_SETTINGS.loggedIn) { if (vc.open) vcClose(); if (dict.on) dictStop(); }
    }
    W.SARA_REFRESH = refresh; refresh();
    setInterval(addButtons, 600); setInterval(vcPoll, 200);
  };
  const s = P.createElement("script"); s.id = "sara-extras"; s.textContent = "(" + code.toString() + ")();";
  P.body.appendChild(s);
})();
"""
