/*! Vaidya Sakhi chat widget v0.1 (DRAFT, see docs/EMBEDDING.md)
 * Embed:  <script src="https://YOUR-SERVER/widget.js" data-api="https://YOUR-SERVER" defer></script>
 * Options (data- attributes or window.VaidyaSakhiConfig): api, mount (CSS selector for inline mode), lang (en|hi)
 * Safety properties: renders all text with textContent (no HTML injection), stores nothing in cookies or
 * localStorage, keeps conversation in memory only, always shows a tap-to-call 112 strip.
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
    en: { title: "Health information assistant", ph: "Type your question", send: "Send", emerg: "Emergency? Call 112",
      mic: "Speak", speak: "Read replies aloud", open: "Open health assistant", close: "Close", think: "Thinking…",
      err: "Sorry, something went wrong. If this is an emergency, call 112.",
      hello: "Hello. I can share general health information. I am an AI, not a doctor. If someone is in danger, call 112.",
      you: "You", bot: "Assistant", lang: "Language", nomic: "Voice input is not supported in this browser." },
    hi: { title: "स्वास्थ्य जानकारी सहायक", ph: "अपना सवाल लिखें", send: "भेजें", emerg: "आपातकाल? 112 पर कॉल करें",
      mic: "बोलें", speak: "उत्तर ज़ोर से सुनें", open: "स्वास्थ्य सहायक खोलें", close: "बंद करें", think: "सोच रहा हूँ…",
      err: "माफ़ कीजिए, कुछ गड़बड़ हुई। अगर यह आपातकाल है तो 112 पर कॉल करें।",
      hello: "नमस्ते। मैं सामान्य स्वास्थ्य जानकारी दे सकता हूँ। मैं एक AI हूँ, डॉक्टर नहीं। अगर कोई खतरे में है तो 112 पर कॉल करें।",
      you: "आप", bot: "सहायक", lang: "भाषा", nomic: "इस ब्राउज़र में आवाज़ से इनपुट उपलब्ध नहीं है।" }
  };

  var CSS = [
    ":host{all:initial;font-family:system-ui,-apple-system,'Segoe UI',Roboto,'Noto Sans','Noto Sans Devanagari',sans-serif;",
    "--bg:#fff;--fg:#14213d;--muted:#5a6275;--accent:#0b5cad;--accent-fg:#fff;--card:#f1f4f9;--emerg:#b00020;--line:#d5dbe6}",
    "@media (prefers-color-scheme:dark){:host{--bg:#141b26;--fg:#eef2f8;--muted:#a9b3c6;--accent:#6db3ff;--accent-fg:#06121f;--card:#1f2937;--emerg:#ff6b81;--line:#35415a}}",
    "*{box-sizing:border-box}",
    ".launch{position:fixed;right:16px;bottom:16px;z-index:2147483000;min-width:56px;min-height:56px;border-radius:28px;border:0;",
    "background:var(--accent);color:var(--accent-fg);font-size:16px;padding:0 20px;cursor:pointer;box-shadow:0 4px 14px rgba(0,0,0,.3)}",
    ".panel{position:fixed;right:16px;bottom:16px;z-index:2147483001;width:min(400px,calc(100vw - 32px));height:min(640px,calc(100vh - 32px));",
    "display:none;flex-direction:column;background:var(--bg);color:var(--fg);border:1px solid var(--line);border-radius:14px;overflow:hidden;box-shadow:0 8px 30px rgba(0,0,0,.35)}",
    ".panel.inline{position:static;width:100%;height:560px;box-shadow:none;display:flex}",
    ".panel.open{display:flex}",
    ".emerg{background:var(--emerg);color:#fff;text-align:center;padding:10px;font-weight:700;font-size:16px;text-decoration:none;display:block}",
    ".emerg:focus-visible,button:focus-visible,textarea:focus-visible,select:focus-visible{outline:3px solid #ffbf47;outline-offset:2px}",
    ".banner{background:#fff3cd;color:#4d3b00;padding:8px 12px;font-size:14px}",
    "header{display:flex;align-items:center;gap:8px;padding:10px 12px;border-bottom:1px solid var(--line)}",
    "header h2{flex:1;margin:0;font-size:16px}",
    "select,button{font:inherit;color:inherit}",
    "select{background:var(--card);border:1px solid var(--line);border-radius:8px;padding:6px;min-height:36px}",
    ".iconbtn{background:transparent;border:1px solid var(--line);border-radius:8px;min-width:44px;min-height:44px;cursor:pointer}",
    ".log{flex:1;overflow-y:auto;padding:12px;display:flex;flex-direction:column;gap:10px}",
    ".msg{max-width:92%;padding:10px 12px;border-radius:12px;white-space:pre-wrap;overflow-wrap:anywhere;line-height:1.45;font-size:16px}",
    ".msg small{display:block;color:var(--muted);font-size:12px;margin-bottom:2px}",
    ".user{align-self:flex-end;background:var(--accent);color:var(--accent-fg)}",
    ".user small{color:inherit;opacity:.8}",
    ".bot{align-self:flex-start;background:var(--card)}",
    ".note{font-size:12px;color:var(--muted);padding:0 12px 6px}",
    "form{display:flex;gap:8px;padding:10px 12px;border-top:1px solid var(--line);align-items:flex-end}",
    "textarea{flex:1;resize:none;min-height:44px;max-height:120px;border:1px solid var(--line);border-radius:10px;padding:10px;background:var(--bg);color:var(--fg);font-size:16px}",
    ".send{background:var(--accent);color:var(--accent-fg);border:0;border-radius:10px;min-height:44px;padding:0 16px;cursor:pointer;font-weight:600}",
    ".send[disabled]{opacity:.5;cursor:not-allowed}",
    "label.speak{display:flex;gap:6px;align-items:center;font-size:13px;padding:0 12px 6px;color:var(--muted)}",
    "@media (prefers-reduced-motion:reduce){*{animation:none!important;transition:none!important}}"
  ].join("");

  var host = document.createElement("div");
  host.setAttribute("data-vaidya-sakhi", "");
  var root = host.attachShadow({ mode: "open" });
  var state = { history: [], busy: false, open: false, speak: false, cfg: null, rec: null };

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
  var langSel = el("select"); langSel.setAttribute("aria-label", "Language");
  [["en", "English"], ["hi", "हिन्दी"]].forEach(function (o) { var op = el("option", null, o[1]); op.value = o[0]; langSel.appendChild(op); });
  var closeBtn = el("button", "iconbtn", "✕"); closeBtn.type = "button";
  var micBtn = el("button", "iconbtn", "🎤"); micBtn.type = "button";
  header.appendChild(h2); header.appendChild(langSel); header.appendChild(closeBtn);
  var log = el("div", "log"); log.setAttribute("role", "log"); log.setAttribute("aria-live", "polite"); log.setAttribute("aria-relevant", "additions");
  var note = el("div", "note");
  var speakLabel = el("label", "speak"); var speakBox = el("input"); speakBox.type = "checkbox";
  var speakText = el("span"); speakLabel.appendChild(speakBox); speakLabel.appendChild(speakText);
  var form = el("form"); var ta = el("textarea"); ta.rows = 1; ta.maxLength = 2000; ta.setAttribute("autocomplete", "off");
  var send = el("button", "send"); send.type = "submit";
  form.appendChild(ta); form.appendChild(micBtn); form.appendChild(send);
  [emerg, banner, header, log, note, speakLabel, form].forEach(function (n) { panel.appendChild(n); });
  panel.setAttribute("aria-labelledby", "vs-title");
  root.appendChild(style); root.appendChild(launch); root.appendChild(panel);

  function labels() {
    h2.textContent = t("title"); launch.textContent = "💬 " + t("title").split(" ")[0]; launch.setAttribute("aria-label", t("open"));
    emerg.textContent = "📞 " + t("emerg"); emerg.setAttribute("aria-label", t("emerg"));
    closeBtn.setAttribute("aria-label", t("close")); micBtn.setAttribute("aria-label", t("mic")); micBtn.title = t("mic");
    ta.placeholder = t("ph"); ta.setAttribute("aria-label", t("ph")); send.textContent = t("send"); speakText.textContent = t("speak");
    langSel.setAttribute("aria-label", t("lang")); langSel.value = lang;
    note.textContent = (state.cfg && state.cfg.disclaimer) || "";
  }

  function add(who, text) {
    var m = el("div", "msg " + who);
    m.appendChild(el("small", null, who === "user" ? t("you") : t("bot")));
    m.appendChild(document.createTextNode(text)); // text node: never parsed as HTML
    log.appendChild(m); log.scrollTop = log.scrollHeight;
    return m;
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
        pending.lastChild.textContent = reply;
        if (res.ok) { state.history.push({ role: "user", content: text }, { role: "assistant", content: reply }); }
        speak(reply);
      }).catch(function () { pending.lastChild.textContent = t("err"); })
      .then(function () { clearTimeout(timer); state.busy = false; send.disabled = false; ta.focus(); });
  }

  function setOpen(v) {
    state.open = v; panel.classList.toggle("open", v); launch.style.display = v || mountSel ? "none" : "";
    if (v) { if (!state.cfg) loadConfig(); ta.focus(); } else { launch.focus(); }
  }

  launch.addEventListener("click", function () { setOpen(true); });
  closeBtn.addEventListener("click", function () { setOpen(false); });
  panel.addEventListener("keydown", function (e) { if (e.key === "Escape" && !mountSel) setOpen(false); });
  langSel.addEventListener("change", function () { lang = langSel.value === "hi" ? "hi" : "en"; labels(); });
  speakBox.addEventListener("change", function () { state.speak = speakBox.checked; if (!state.speak && "speechSynthesis" in window) window.speechSynthesis.cancel(); });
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
  window.VaidyaSakhi = { open: function () { setOpen(true); }, close: function () { setOpen(false); }, _root: root };
})();
