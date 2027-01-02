# ADR 0004: Production requires a hash-bound clinician approval record

Status: accepted, 2026-12-24

## Context
The assistant must not serve real patients before qualified people have reviewed what it says. Reviews are meaningless if the reviewed text can change afterwards.

## Decision
Production mode (`VSAI_MODE=production`) refuses to start unless `approvals/launch_approval.json` records a registered clinician (name, registration number, council, date), a safety reviewer and the scope, the SHA-256 of the system prompt, safety policy, fixed messages, detector, patterns and safety evaluation cases still matches, and the approved provider/model/triage configuration exactly matches the live environment. The default mode is a labelled staging mode. The record is created by `tools/apply_review.py` from the reviewer's own response file and merged through a pull request.

## Consequences
Accidents (editing a prompt after sign-off, deploying unreviewed text or changing the model after evaluation) fail closed. This is a procedural control: someone with write access could forge the file, so CODEOWNERS and branch protection matter, and it is not proof that a named person really reviewed. Any change to a covered file or model setting needs a fresh review.
