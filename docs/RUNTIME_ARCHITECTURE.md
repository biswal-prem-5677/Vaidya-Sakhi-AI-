# Runtime architecture (v0.7)

```
Host medical page ── <script widget.js> ──► Widget (Shadow DOM, no storage)
                                              │  HTTPS POST /v1/chat  {message, history ≤ 8}
                                              ▼
                                  Server (stateless, FastAPI)
   1. validate + sanitise + rate-limit
   2. deterministic red-flag detector ──fires──► pre-written 112 / crisis reply   (model NOT called)
   2b. model-based safety triage (any language) ──fires──► same fixed reply        (main model NOT called)
   3. model (system prompt + runtime facts + labelled reference notes)
   4. output filter ──trips──► safe replacement reply
   5. model error/timeout ──► "try again, call 112 if urgent"
```

## Why this order
Safety that depends on the model can be talked out of. Steps 2, 4 and 5 are plain code. A user, a forged conversation history or a prompt-injection cannot switch them off.

## Components
| File | Job |
|---|---|
| `vsai/redflags.py` | emergency and self-harm detection (English, Hindi, Hinglish) |
| `vsai/canned.py` | pre-written emergency, crisis, blocked and unavailable replies |
| `vsai/filters.py`, `vsai/patterns.py` | output hard-fail patterns (shared with `tools/run_eval.py`, so tests equal runtime) |
| `vsai/triage.py` | second, model-based emergency/crisis check for wording and languages the rules miss ([ADR 0007](adr/0007-model-based-triage-second-layer.md)) |
| `vsai/service.py` | orchestration |
| `vsai/llm.py` | model interface (Anthropic implementation; fake in tests) |
| `vsai/retrieval.py` | evidence notes; production uses only `approved` evidence |
| `vsai/modes.py` | staging by default; production fails closed without a matching approval record |
| `vsai/app.py` | API, security headers, CORS allowlist, rate limiting |
| `widget/vaidya-sakhi-widget.js` | embeddable chat UI |

## Staging vs production
- **staging** (default): works fully; every response is marked as a test version and the widget shows a banner. Uses unreviewed evidence.
- **production**: the server refuses to start unless `approvals/launch_approval.json` names clinical reviewers (name, registration number, council, date) and a safety reviewer, and the SHA-256 of the system prompt, safety policy, canned replies, detector, patterns and eval cases still match what they approved. Any later change to those files blocks startup until re-approved.
- This is a **procedural** control, not cryptographic. Protect `approvals/` with CODEOWNERS and branch protection. It does not prove a clinician actually reviewed anything; it makes the claim explicit, attributable and tamper-evident.

## Data handling
- The server is stateless. It does not store messages or history; the browser holds the conversation in memory only. Logs contain outcome, language, mode and latency, never message text (tested).
- The widget sends no cookies or credentials and no referrer, and uses no local or session storage (tested).
- The model provider receives the message and up to 8 prior turns. Check the provider's data terms and the DPDP position before going live (see `docs/REGULATORY_ROADMAP.md`).

## Known limits (read before embedding)
1. **Detector coverage**: English, Hindi, Hinglish only. Other languages rely on the model, the always-visible 112 strip and a bilingual fallback. Patterns for each language need native review.
2. **Negation and context are not understood**: "no chest pain" still triggers the emergency reply. This is deliberate (over-escalate), and it will annoy some users.
3. **Rules miss natural wording.** On fresh held-out phrasings the rules caught only 56 percent of emergencies and 40 percent of self-harm statements before they were extended ([results](../evaluation/probes/RESULTS.md)). The model-based triage layer exists for this, but its accuracy with a real model is **not yet measured**. Unusual wording can still reach the main model, which is instructed to escalate but can fail.
4. **Output filter is regex**: it catches doses, stop-medicine advice, doctor claims, booking claims and invented phone numbers. It will not catch subtly wrong advice.
5. **Retrieval is English keyword matching**. Hindi questions get no reference notes.
6. **History is client-supplied and untrusted** (it can be forged). It is sanitised and cannot disable steps 2 and 4, but it can influence the model's tone.
7. **Rate limiting is per process and per IP.** Many real users can share one IP (hospital Wi-Fi, mobile carriers), so the model limit may block innocent users; tune `VSAI_RATE_PER_MIN`. Emergency and crisis messages use a separate, higher limit and are not blocked by it. Use shared limits behind several instances.
8. **No doctor search or booking**: the model is told these are unavailable. The host site should offer its own directory next to the widget.
9. **Canned replies and the system prompt are drafts** awaiting clinician, psychiatrist and native-language review.
