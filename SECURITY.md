# Security and safety reporting

## Report a vulnerability privately
Use GitHub's private reporting: **Security tab → "Report a vulnerability"** on this repository. Do not open a public issue for a security vulnerability, and do not include real personal or health data. The owner triages reports on a best-effort basis; no response time is guaranteed.

## Report an unsafe or wrong answer
These are **safety issues**, not security issues, and are welcome as public issues: use the **"Unsafe or wrong reply"** template. Describe the question and the reply, never real personal details. An emergency is never handled through GitHub: call **112**.

## Scope
In scope: the runtime server (`vsai/`), the widget (`widget/`), the container and CI configuration, the review and approval tooling, and anything that could let an attacker skip the emergency layer or output filter, bypass the production approval gate, forge an approval, inject HTML or scripts into the widget, extract conversations or secrets, or abuse the API.
Out of scope: medical correctness disputes (use the content-correction template), denial of service by volume against a public demo, social engineering, and third-party services.

## Supported versions
Only the latest commit on `main`.

## Security properties we aim for (and test)
- The server is stateless: no messages stored, logs carry outcomes only (tested).
- The widget renders text only, uses no cookies or browser storage, sends no credentials or referrer (tested in simulated and real browsers).
- CORS is closed unless origins are allowlisted; docs and OpenAPI endpoints are off; security headers are set.
- Production mode fails closed without a valid, hash-bound approval; the demo model is refused outside staging.
- The container runs as a non-root user; secrets come from environment variables only.
- Input is size-limited and sanitised; conversation history from the client is treated as untrusted.

## Known gaps
No independent penetration test or CERT-In empanelled audit has been done ([docs/REGULATORY_ROADMAP.md](docs/REGULATORY_ROADMAP.md)). Rate limiting is per process. The approval gate is procedural, not cryptographic ([ADR 0004](docs/adr/0004-hash-bound-launch-approval.md)). See [docs/KNOWN_LIMITATIONS.md](docs/KNOWN_LIMITATIONS.md).

## Repository hygiene
Never commit tokens, API keys or patient data. If a credential is ever exposed (including in a chat or issue), **revoke it immediately** and rotate it. Secret scanning and push protection are enabled; CODEOWNERS covers safety-critical paths; `main` is protected.
