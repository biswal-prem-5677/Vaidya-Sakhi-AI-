# Security and Data Protection

## Never commit
Access tokens, API keys, real patient data, real conversations, Aadhaar or other identifiers. `.gitignore` blocks common patterns but is not a safeguard on its own.

## If a credential is exposed
Revoke it immediately, then rotate. Assume anything pasted in chat, an issue, or a commit is compromised.

## Repository hardening (owner to enable on GitHub)
- Branch protection on `main`: require PRs, 1+ review, passing CI, no force-push.
- CODEOWNERS for `schemas/`, `docs/SAFETY_POLICY.md`, `prompts/` (clinical reviewer required).
- Enable secret scanning and push protection; enable Dependabot.
- Require signed commits where possible.

## Tamper resistance
- Schema and policy changes need a changelog entry and an ADR.
- CI rejects any record with `approved_for_*: true` unless the review block has named reviewers and dates.
- Release artifacts carry SHA-256 hashes listed in the release manifest.

## Runtime assistant (future)
Prompt-injection resistance, no disclosure of system prompts or other users' data, consent before location or booking, DPDP Act 2023 compliance for health data, encrypted storage and minimal retention. Report vulnerabilities privately to the repository owner.
