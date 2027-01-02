# Clinical review workflow

How content becomes "approved", who is involved, and what approval does and does not mean.

## Roles
| Role | Who | Does |
|---|---|---|
| Owner | Project owner | Sends the packet, applies the response, merges the pull request |
| Clinical reviewer | **Registered medical practitioner** | Judges medical accuracy and safety of policy, messages, prompt, sample replies and evidence |
| Safety reviewer | A second clinician (recommended) | Independent second look; required for approval records |
| Language reviewer | Native speaker with health-communication knowledge | Judges naturalness, correctness and meaning-preservation of each language |
| Psychiatrist (recommended) | Mental-health professional | Reviews self-harm and distorted-belief handling in the prompt and crisis messages |

## The flow (about 60 to 90 minutes in total, **but it can be done in pieces**)
Regular, informal testing by doctors uses the [clinician test console](CLINICIAN_TESTING.md) and needs no sign-off. The formal packet below is only for approving public use. It saves progress, so a reviewer can do sections 2, 3 and 4 first (about 20 minutes), come back later with **Load saved review**, and colleagues can each do a part; `apply_review.py` merges the files and the most cautious answer wins per item.
1. **Generate the packet:** set the exact evaluated `VSAI_MODEL` and any `VSAI_TRIAGE_MODEL`/provider/triage settings, then run `python tools/build_review_packet.py`. The generated [`review/CLINICAL_REVIEW_PACKET.html`](review/CLINICAL_REVIEW_PACKET.html) displays and embeds that runtime model configuration alongside the SHA-256 hashes of the reviewed files. Do not generate a production review packet with a blank model ID.
2. **Review:** the clinician reads each section and ticks OK or Change (and writes the correction): safety policy, fixed emergency and crisis messages in every language, the detector's trigger and non-trigger phrases, the AI instructions, each sample conversation, every evidence fact against its source link, and the hazard list. They add their name, registration number, council, date and scope, then click **Download my review**.
3. **Apply:** run `python tools/apply_review.py vaidya-sakhi-review.json` in the same model environment used to generate the packet (optionally `--write-approval`, `--approve-for-evaluation`). The launch approval stores the exact provider, primary model, triage-enabled flag and effective triage model; production startup compares all four values with the live environment.
   - It **refuses** if any reviewed file or model configuration changed since the packet was generated, or if the clinician's details are incomplete.
   - It updates review statuses and reviewer lists on the pilot records and evidence.
   - It never sets `approved_for_training`. `approved_for_evaluation` needs three approved reviews, approved evidence and fully verified sources.
   - It writes `approvals/launch_approval.json` only if the overall decision, policy, prompt, detector and **every** fixed message are approved and a safety reviewer is named; otherwise it lists exactly what is missing.
4. **Corrections** the reviewer asks for are **not** applied automatically. Make them in a pull request, regenerate the packet and ask for a re-review of what changed.
5. **Merge by pull request** so the approval is attributable in git history. `main` is protected.

## Statuses
`pending` → `in_review` (changes requested) → `approved` or `rejected`, tracked separately for clinical, language and safety review on every record, and for every evidence record.

## Review depth
Review 100 percent of: emergency and crisis messages, medication, paediatric, pregnancy and mental-health content, the system prompt and the safety policy. A documented sample is acceptable only for low-risk education content, and only after the high-risk content has passed.

## Re-review triggers
Any change to a safety-critical file; a guideline or source update; a failure found by the live evaluation; an incident report; adding a language. Production mode enforces the file-change trigger: it will not start until a new approval matches the new hashes ([ADR 0004](adr/0004-hash-bound-launch-approval.md)).

## What approval means, and does not
It records that a named practitioner read exactly these files and judged them acceptable for the stated scope. It is **not** a regulatory approval, a validation of real-world performance, a guarantee against failure, or proof of the reviewer's identity. Regulatory and legal steps are separate ([REGULATORY_ROADMAP.md](REGULATORY_ROADMAP.md)). Disagreements between reviewers go to a senior clinician; unresolved means rejected.
