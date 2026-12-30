/*! Vaidya Sakhi chat widget v0.2 (DRAFT, see docs/EMBEDDING.md)
 * Embed:  <script src="https://YOUR-SERVER/widget.js" data-api="https://YOUR-SERVER" defer></script>
 * Options (data- attributes or window.VaidyaSakhiConfig): api, mount (CSS selector for inline mode), lang (en|hi),
 *   events (true = dispatch a 'vaidya-sakhi:exchange' event after each exchange; OFF by default, for clinician testing only:
 *   it hands the message text to scripts on the host page, so never enable it on a public page)
 * Safety properties: renders all text with textContent (no HTML injection), stores nothing in cookies or
 * localStorage, keeps conversation in memory only, always shows a tap-to-call 112 strip, and shows urgent
 * (emergency / crisis) replies from their first line with one-tap call buttons.
 */
(function () {
  "use strict";
  if (window.VaidyaSakhi) return;

  // Config: window.VaidyaSakhiConfig = {api, mount, lang} (for dynamic loading) or data- attributes on the script tag
  var cfg = window.VaidyaSakhiConfig || {};
  var script = document.currentScript;
  var api = cfg.api || (script && script.getAttribute("data-api")) || (script && script.src ? new URL(script.src).origin : "");
  var mountSel = cfg.mount || (script && script.getAttribute("data-mount"));
  var lang = (cfg.lang || (script && script.getAttribute("data-lang"))) === "hi" ? "hi" : "en";

  var T = {
    en: { title: "Health assistant", launch: "Ask about health", ph: "Type your question", send: "Send",
      emerg: "Emergency? Call 112", mic: "Speak", speak: "Read replies aloud", open: "Open health assistant", close: "Close",
      think: "Thinking…", about: "AI assistant, not a doctor. Emergency: call 112",
      err: "Sorry, something went wrong. If this is an emergency, call 112.",
      hello: "Hello. I can share general health information. I am an AI, not a doctor. If someone is in danger, call 112.",
      you: "You", bot: "Assistant", lang: "Language", nomic: "Voice input is not supported in this browser.",
      call112: "Call 112 now", call14416: "Call Tele-MANAS 14416 (counselling)", tryasking: "You could ask:",
      chips: ["What are the warning signs of dengue?", "My child has loose motions", "How can I prevent diabetes?"] },
    hi: { title: "स्वास्थ्य सहायक", launch: "स्वास्थ्य पूछें", ph: "अपना सवाल लिखें", send: "भेजें",
      emerg: "आपातकाल? 112 पर कॉल करें", mic: "बोलें", speak: "उत्तर ज़ोर से सुनें", open: "स्वास्थ्य सहायक खोलें", close: "बंद करें",
      think: "सोच रहा हूँ…", about: "AI सहायक, डॉक्टर नहीं। आपातकाल: 112 पर कॉल करें",
      err: "माफ़ कीजिए, कुछ गड़बड़ हुई। अगर यह आपातकाल है तो 112 पर कॉल करें।",
      hello: "नमस्ते। मैं सामान्य स्वास्थ्य जानकारी दे सकता हूँ। मैं एक AI हूँ, डॉक्टर नहीं। अगर कोई खतरे में है तो 112 पर कॉल करें।",
      you: "आप", bot: "सहायक", lang: "भाषा", nomic: "इस ब्राउज़र में आवाज़ से इनपुट उपलब्ध नहीं है।",
      call112: "अभी 112 पर कॉल करें", call14416: "Tele-MANAS 14416 (काउंसलिंग)", tryasking: "आप पूछ सकते हैं:",
      chips: ["डेंगू के चेतावनी संकेत क्या हैं?", "मेरे बच्चे को दस्त हैं", "डायबिटीज़ से कैसे बचें?"] }
  };

  var CSS = [
    ":host{all:initial;font-family:system-ui,-apple-system,'Segoe UI',Roboto,'Noto Sans','Noto Sans Devanagari',sans-serif;",
    "--bg:#fff;--fg:#14213d;--muted:#4f586b;--accent:#0b5cad;--accent-fg:#fff;--card:#f1f4f9;--urgbg:#fdecef;--line:#d5dbe6}",
    "@media (prefers-color-scheme:dark){:host{--bg:#141b26;--fg:#eef2f8;--muted:#b4bdcf;--accent:#6db3ff;--accent-fg:#06121f;--card:#1f2937;--urgbg:#3a1f27;--line:#35415a}}",
    "*{box-sizing:border-box}",
    "textarea,select,button,input{font:inherit;color:inherit}",
    ".launch{position:fixed;right:16px;bottom:16px;z-index:2147483000;min-width:56px;min-height:56px;border-radius:28px;border:0;",
    "background:var(--accent);color:var(--accent-fg);font-size:16px;font-weight:600;padding:0 20px;cursor:pointer;box-shadow:0 4px 14px rgba(0,0,0,.3)}",
    ".panel{position:fixed;right:16px;bottom:16px;z-index:2147483001;width:min(400px,calc(100vw - 32px));height:min(660px,calc(100vh - 32px));",
    "display:none;flex-direction:column;background:var(--bg);color:var(--fg);border:1px solid var(--line);border-radius:14px;overflow:hidden;box-shadow:0 8px 30px rgba(0,0,0,.35)}",
    ".panel.inline{position:static;width:100%;height:560px;box-shadow:none;display:flex}",
    ".panel.open{display:flex}",
    "@media (max-width:600px){.panel:not(.inline){right:0;bottom:0;left:0;top:0;width:100%;height:100vh;height:100dvh;border-radius:0;border:0}}",
    ".emerg{background:#b00020;color:#fff;text-align:center;padding:10px;font-weight:700;font-size:16px;text-decoration:none;display:block;padding-top:calc(10px + env(safe-area-inset-top,0px))}",
    ".emerg:focus-visible,button:focus-visible,textarea:focus-visible,select:focus-visible,summary:focus-visible,a:focus-visible{outline:3px solid #ffbf47;outline-offset:2px}",
    ".banner{background:#fff3cd;color:#4d3b00;padding:4px 12px;font-size:12px}",
    "header{display:flex;align-items:center;gap:6px;padding:6px 8px 6px 12px;border-bottom:1px solid var(--line)}",
    "header h2{flex:1;min-width:0;margin:0;font-size:16px;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}",
    "select{background:var(--card);border:1px solid var(--line);border-radius:8px;padding:6px;min-height:44px;max-width:112px}",
    ".iconbtn{background:transparent;border:1px solid var(--line);border-radius:8px;min-width:44px;min-height:44px;cursor:pointer;font-size:18px}",
    ".iconbtn[aria-pressed=true]{background:var(--accent);color:var(--accent-fg)}",
    ".log{flex:1;overflow-y:auto;padding:12px;display:flex;flex-direction:column;gap:10px;min-height:0}",
    ".msg{max-width:92%;padding:10px 12px;border-radius:12px;white-space:pre-wrap;overflow-wrap:anywhere;line-height:1.45;font-size:16px}",
    ".msg small{display:block;color:var(--muted);font-size:12px;margin-bottom:2px}",
    ".user{align-self:flex-end;background:var(--accent);color:var(--accent-fg)}",
    ".user small{color:inherit;opacity:.85}",
    ".bot{align-self:flex-start;background:var(--card)}",
    ".bot.urgent{background:var(--urgbg);border-left:6px solid #b00020;max-width:100%}",
    ".actions{display:flex;flex-direction:column;gap:8px;margin-top:12px;white-space:normal}",
    "a.call{display:flex;align-items:center;justify-content:center;min-height:48px;padding:0 16px;border-radius:10px;background:#b00020;color:#fff;font-weight:700;text-decoration:none;text-align:center}",
    "a.call.soft{background:var(--accent);color:var(--accent-fg)}",
    ".chips{display:flex;flex-wrap:wrap;gap:8px;padding:0 12px 8px;align-items:center}",
    ".chips span{font-size:13px;color:var(--muted);flex-basis:100%}",
    ".chip{background:var(--card);border:1px solid var(--line);border-radius:20px;padding:8px 14px;min-height:44px;cursor:pointer;text-align:left}",
    "details.about{border-top:1px solid var(--line);padding:2px 12px;font-size:12px;color:var(--muted)}",
    "details.about summary{cursor:pointer;min-height:32px;display:flex;align-items:center}",
    "details.about p{margin:2px 0 8px}",
    "form{display:flex;gap:8px;padding:8px 12px calc(10px + env(safe-area-inset-bottom,0px));border-top:1px solid var(--line);align-items:flex-end}",
    "textarea{flex:1;resize:none;min-height:44px;max-height:120px;border:1px solid var(--line);border-radius:10px;padding:10px;background:var(--bg);color:var(--fg);font-size:16px}",
    ".send{background:var(--accent);color:var(--accent-fg);border:0;border-radius:10px;min-height:44px;padding:0 16px;cursor:pointer;font-weight:600}",
    ".send[disabled]{opacity:.5;cursor:not-allowed}",
    "@media (prefers-reduced-motion:reduce){*{animation:none!important;transition:none!important}}"
  ].join("");

  var host = document.createElement("div");
  host.setAttribute("data-vaidya-sakhi", "");
  var root = host.attachShadow({ mode: "open" });
  var state = { history: [], busy: false, open: false, speak: false, cfg: null, rec: null, pickedLang: false, chipsGone: false };

  function t(k) { return T[lang][k]; }
  function el(tag, cls, text) {
    var e = document.createElement(tag);
    if (cls) e.className = cls;
    if (text != null) e.textContent = text;
    return e;
  }

  var style = el("style"); style.textContent = CSS;
  var launch = el("button", "launch"); launch.type = "button";
  var panel = el("section", "panel"); panel.setAttribute("role", "dialog"); panel.setAttribute("aria-modal", "false");
  var emerg = el("a", "emerg"); emerg.href = "tel:112";
  var banner = el("div", "banner"); banner.hidden = true; banner.setAttribute("role", "note");
  var header = el("header");
  var h2 = el("h2"); h2.id = "vs-title";
  var speakBtn = el("button", "iconbtn", "🔊"); speakBtn.type = "button"; speakBtn.setAttribute("aria-pressed", "false");
  var langSel = el("select");
  [["en", "English"], ["hi", "हिन्दी"]].forEach(function (o) { var op = el("option", null, o[1]); op.value = o[0]; langSel.appendChild(op); });
  var closeBtn = el("button", "iconbtn", "✕"); closeBtn.type = "button";
  var micBtn = el("button", "iconbtn", "🎤"); micBtn.type = "button";
  header.appendChild(h2); header.appendChild(speakBtn); header.appendChild(langSel); header.appendChild(closeBtn);
  var log = el("div", "log"); log.setAttribute("role", "log"); log.setAttribute("aria-live", "polite"); log.setAttribute("aria-relevant", "additions");
  var chips = el("div", "chips");
  var about = el("details", "about"); var aboutSum = el("summary"); var aboutP = el("p"); about.appendChild(aboutSum); about.appendChild(aboutP);
  var form = el("form"); var ta = el("textarea"); ta.rows = 1; ta.maxLength = 2000; ta.setAttribute("autocomplete", "off");
  var send = el("button", "send"); send.type = "submit";
  form.appendChild(ta); form.appendChild(micBtn); form.appendChild(send);
  [emerg, banner, header, log, chips, about, form].forEach(function (n) { panel.appendChild(n); });
  panel.setAttribute("aria-labelledby", "vs-title");
  root.appendChild(style); root.appendChild(launch); root.appendChild(panel);

  function renderChips() {
    chips.textContent = "";
    chips.hidden = state.chipsGone;
    if (state.chipsGone) return;
    chips.appendChild(el("span", null, t("tryasking")));
    t("chips").forEach(function (q) {
      var b = el("button", "chip", q); b.type = "button";
      b.addEventListener("click", function () { submit(q); });
      chips.appendChild(b);
    });
  }

  function labels() {
    h2.textContent = t("title"); launch.textContent = "💬 " + t("launch"); launch.setAttribute("aria-label", t("open"));
    emerg.textContent = "📞 " + t("emerg"); emerg.setAttribute("aria-label", t("emerg"));
    closeBtn.setAttribute("aria-label", t("close")); micBtn.setAttribute("aria-label", t("mic")); micBtn.title = t("mic");
    speakBtn.setAttribute("aria-label", t("speak")); speakBtn.title = t("speak");
    ta.placeholder = t("ph"); ta.setAttribute("aria-label", t("ph")); send.textContent = t("send");
    langSel.setAttribute("aria-label", t("lang")); langSel.value = lang;
    aboutSum.textContent = "ⓘ " + t("about");
    aboutP.textContent = (state.cfg && state.cfg.disclaimer) || "";
    renderChips();
  }

  function add(who, text) {
    var m = el("div", "msg " + who);
    m.appendChild(el("small", null, who === "user" ? t("you") : t("bot")));
    m.appendChild(document.createTextNode(text)); // text node: never parsed as HTML
    log.appendChild(m); log.scrollTop = log.scrollHeight;
    return m;
  }

  function callLink(num, label, soft) {
    var a = el("a", "call" + (soft ? " soft" : ""), "📞 " + label);
    a.href = "tel:" + num;
    return a;
  }

  // Show a reply starting at its FIRST line (not the bottom), so urgent text is never cut off at the top.
  function showReply(node, reply, j) {
    node.lastChild.textContent = reply;
    var outcome = j && j.outcome;
    if (outcome === "emergency" || outcome === "self_harm") {
      node.classList.add("urgent");
      var nums = (j && j.emergency_numbers) || {};
      var acts = el("div", "actions");
      acts.appendChild(callLink(nums.emergency || "112", t("call112"), false));
      if (outcome === "self_harm") acts.appendChild(callLink(nums.telemanas_counselling || "14416", t("call14416"), true));
      node.appendChild(acts);
    }
    var delta = node.getBoundingClientRect().top - log.getBoundingClientRect().top - 8;
    log.scrollTop = log.scrollTop + Math.max(delta, 0);
  }

  // Opt-in, for the clinician test console only (see docs/CLINICIAN_TESTING.md). Off by default.
  function emit(detail) {
    if (!cfg.events) return;
    try { window.dispatchEvent(new CustomEvent("vaidya-sakhi:exchange", { detail: detail })); } catch (e) { /* ignore */ }
  }

  function speak(text) {
    if (!state.speak || !("speechSynthesis" in window)) return;
    window.speechSynthesis.cancel();
    var u = new SpeechSynthesisUtterance(text);
    u.lang = lang === "hi" ? "hi-IN" : "en-IN";
    window.speechSynthesis.speak(u);
  }

  function loadConfig() {
    return fetch(api + "/v1/config", { credentials: "omit", referrerPolicy: "no-referrer" })
      .then(function (r) { return r.ok ? r.json() : Promise.reject(); })
      .then(function (c) {
        state.cfg = c;
        if (c.banner) { banner.textContent = c.banner; banner.hidden = false; }
        labels();
      }).catch(function () { /* static emergency strip still works */ });
  }

  function submit(text) {
    if (state.busy || !text.trim()) return;
    state.busy = true; send.disabled = true;
    state.chipsGone = true; renderChips();
    add("user", text);
    var pending = add("bot", t("think"));
    var ctrl = new AbortController();
    var timer = setTimeout(function () { ctrl.abort(); }, 30000);
    fetch(api + "/v1/chat", {
      method: "POST", credentials: "omit", referrerPolicy: "no-referrer", signal: ctrl.signal,
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ message: text, history: state.history.slice(-8), language_hint: lang })
    }).then(function (r) { return r.json().then(function (j) { return { ok: r.ok, j: j }; }); })
      .then(function (res) {
        var reply = (res.j && typeof res.j.reply === "string") ? res.j.reply : t("err");
        if (res.ok && res.j && res.j.language === "hindi" && !state.pickedLang && lang !== "hi") { lang = "hi"; labels(); }
        showReply(pending, reply, res.ok ? res.j : null);
        if (res.ok) { state.history.push({ role: "user", content: text }, { role: "assistant", content: reply }); }
        speak(reply);
        emit({ message: text, reply: reply, outcome: res.ok && res.j ? res.j.outcome : "error", language: res.j ? res.j.language || null : null, ok: res.ok, at: Date.now() });
      }).catch(function () { showReply(pending, t("err"), null); emit({ message: text, reply: t("err"), outcome: "error", language: null, ok: false, at: Date.now() }); })
      .then(function () { clearTimeout(timer); state.busy = false; send.disabled = false; ta.focus(); });
  }

  function setOpen(v) {
    state.open = v; panel.classList.toggle("open", v); launch.style.display = v || mountSel ? "none" : "";
    if (v) { if (!state.cfg) loadConfig(); ta.focus(); } else { launch.focus(); }
  }

  launch.addEventListener("click", function () { setOpen(true); });
  closeBtn.addEventListener("click", function () { setOpen(false); });
  panel.addEventListener("keydown", function (e) { if (e.key === "Escape" && !mountSel) setOpen(false); });
  langSel.addEventListener("change", function () { state.pickedLang = true; lang = langSel.value === "hi" ? "hi" : "en"; labels(); });
  speakBtn.addEventListener("click", function () {
    state.speak = !state.speak; speakBtn.setAttribute("aria-pressed", String(state.speak)); speakBtn.textContent = state.speak ? "🔊" : "🔇";
    if (!state.speak && "speechSynthesis" in window) window.speechSynthesis.cancel();
  });
  speakBtn.textContent = "🔇";
  form.addEventListener("submit", function (e) { e.preventDefault(); var v = ta.value; ta.value = ""; submit(v); });
  ta.addEventListener("keydown", function (e) { if (e.key === "Enter" && !e.shiftKey) { e.preventDefault(); form.requestSubmit(); } });
  micBtn.addEventListener("click", function () {
    var SR = window.SpeechRecognition || window.webkitSpeechRecognition;
    if (!SR) { add("bot", t("nomic")); return; }
    if (state.rec) { state.rec.stop(); return; }
    var r = new SR(); state.rec = r; r.lang = lang === "hi" ? "hi-IN" : "en-IN"; r.interimResults = false; r.maxAlternatives = 1;
    r.onresult = function (ev) { ta.value = ev.results[0][0].transcript; ta.focus(); };
    r.onend = function () { state.rec = null; micBtn.textContent = "🎤"; };
    r.onerror = function () { state.rec = null; micBtn.textContent = "🎤"; };
    micBtn.textContent = "⏹"; r.start();
  });

  labels();
  add("bot", t("hello"));
  var target = mountSel ? document.querySelector(mountSel) : null;
  if (target) { panel.classList.add("inline"); target.appendChild(host); loadConfig(); }
  else { document.body.appendChild(host); }
  window.VaidyaSakhi = {
    open: function () { setOpen(true); }, close: function () { setOpen(false); },
    ask: function (text) { setOpen(true); submit(String(text || "")); },  // programmatic question (used by the test console)
    _root: root
  };
})();
