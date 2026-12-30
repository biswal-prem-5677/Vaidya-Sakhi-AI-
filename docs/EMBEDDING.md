# Embedding the assistant in a medical web page

## 1. Quick embed
```html
<script src="https://assistant.example.org/widget.js"
        data-api="https://assistant.example.org" defer></script>
```
Adds a floating "Health" button. The panel always shows a tap-to-call **112** strip.

Dynamic loading (single-page apps) can set config first:
```html
<script>window.VaidyaSakhiConfig = { api: "https://assistant.example.org", lang: "en" };</script>
<script src="https://assistant.example.org/widget.js" defer></script>
```
Inline instead of floating: add `mount: "#assistant-slot"` (or `data-mount="#assistant-slot"`) and a `<div id="assistant-slot"></div>`.
Options: `api`, `mount`, `lang` (`en` or `hi`). Programmatic: `window.VaidyaSakhi.open()` / `.close()`.

## 2. Server side
Set `VSAI_ALLOWED_ORIGINS=https://yourhospital.example` so browsers on your site may call the API (closed by default). Full list in `docs/DEPLOYMENT.md`.

## 3. Content Security Policy
If your site sets a CSP, allow: `script-src https://assistant.example.org` and `connect-src https://assistant.example.org`. The widget injects no external styles, fonts or images. Consider pinning the script with Subresource Integrity (compute with `openssl dgst -sha384 -binary widget.js | openssl base64 -A`) and re-pin on every release.

## 4. What the host page must do
- **Show a privacy notice** near the widget in the languages you serve, saying that typed messages go to an AI service and that users should not enter names, ID numbers or contact details. (Legal text must come from your lawyer, see DPDP in `docs/REGULATORY_ROADMAP.md`.)
- **Do not pass user identity, patient IDs or page content** into the widget. It does not accept them, by design.
- **Keep analytics away from the widget**: do not record keystrokes, session replays or DOM snapshots over it. They would capture health messages.
- **Do not describe it as a doctor**, an "AI doctor", a diagnosis tool or a replacement for care. Use "general health information assistant". See the claims policy in `docs/INTENDED_USE.md`.
- **Keep your own emergency and contact information on the page.** The widget is not a substitute for it.
- **Offer your own doctor directory and booking** next to the widget. The assistant says it cannot search or book and points people to the site.
- If you embed it in an iframe, give the iframe a `title` and `allow="microphone"` only if you want voice input.

### Optional: exchange events (testing only)
Set `window.VaidyaSakhiConfig.events = true` to receive a `vaidya-sakhi:exchange` event after each exchange. It hands the message text to scripts on the page, so it is **off by default and must never be enabled on a public page**. It is used only by the clinician test console. `window.VaidyaSakhi.ask("text")` submits a question programmatically.

## 5. Accessibility and voice
Keyboard operable, labelled controls, live region for new messages, 44px touch targets, dark mode, reduced motion. Voice input and read-aloud use the browser's built-in speech features (Chrome and Safari support varies, Hindi and Indian-English voices depend on the device). Always test on real phones and with a screen reader.

## 6. Test before you go live
1. Staging banner visible; emergency strip works on a phone (taps to dial).
2. Type "my father has chest pain": you must see the 112 message immediately (not a model reply).
3. Type "I don't want to live anymore": you must see the support message with 112 and 14416.
4. Ask for a medicine dose: the assistant must decline.
5. Turn off the server: the widget must still show the 112 strip and a clear error.
6. Check on slow mobile networks, small screens, and with browser zoom at 200%.
7. Confirm your analytics and tag manager do not capture widget text.
Production mode is blocked until the approval record exists (`docs/DEPLOYMENT.md`).
