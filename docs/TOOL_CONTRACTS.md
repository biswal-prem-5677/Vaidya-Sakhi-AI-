# Tool contracts (v0.1 draft)

Machine-readable definitions: `schemas/tools.json`. Checked in CI by `tools/check_tool_contracts.py`. **No backend exists yet.** This defines what a backend must enforce so safety never rests on the model alone.

| Tool | Purpose | Safeguards |
|---|---|---|
| `find_doctors` | provider search | needs `location_consent: true`; returns only directory records with `verification_source` and `last_verified`; max 5 |
| `nearby_hospitals` | hospital search | same consent rule; optional emergency-department filter |
| `clinic_timings` | hours and availability | only for a `provider_id` returned earlier; no free-text names |
| `propose_booking` | create a DRAFT | returns only `awaiting_user_confirmation`; needs data-sharing consent |
| `medicine_lookup` | label-level general info | never accepts or returns doses; flags ambiguous names |

## Never exposed to the model
`confirm_booking`, `cancel_booking`, `read_patient_history`, `send_message_to_provider`. A booking exists only after the user presses a confirmation control in the app; the model cannot create or pass that confirmation (see ADR 0002).

## Backend duties (not model duties)
Authenticate users; verify providers against an authoritative directory; log tool calls; rate-limit; reject any tool input that fails the schema; strip dose content from drug-lookup output; never forward conversation text to providers without explicit consent; comply with DPDP Act 2023 and the Telemedicine Practice Guidelines (legal review pending).
