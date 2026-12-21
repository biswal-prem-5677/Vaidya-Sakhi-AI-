# Verification notes (2026-12-21)

## Tele-MANAS
- Verified: short code **14416**, free, confidential, 24x7, multilingual (MoHFW release via PIB, 9 Oct 2026, opened in full).
- **Conflict:** the long toll-free form appears as "1-800-91-4416" (Oct 2022 launch release, seen in search excerpt) and "1-800-891-4416" / "1800-89-14416" (later releases and DGHS page, search excerpts). Use only 14416 until the long form is re-verified from an opened official page.
- Tele-MANAS is a counselling service. It must not be presented as an emergency ambulance or police service.

## 112 (ERSS)
- MHA's ERSS page (search excerpt, not opened) describes 112 as India's single emergency number. ERSS 2.0 guidelines (MHA, Jan 2026, search excerpt) exist. Both are `partially_verified` until opened.
- Reports indicate older numbers (100, 101, 108, 1090) are being integrated into 112 on a state-by-state basis. Whether **108** works in a given state is **unverified**: do not present 108 as universal. Policy: lead with 112; mention 108 only as "ambulance number in many states".

## NCVBDC dengue guideline 2023
- Located (search excerpt of cover and contents), not opened. Contents include triage, management of moderate and severe dengue, high-risk groups, and primary-health-centre management. Evidence extraction queued; no claims taken from it yet.
- Older NVBDCP dengue guidelines (2007/2014 era) also exist and may be superseded; do not mix them with the 2023 edition.

## NCVBDC National Guidelines for Clinical Management of Dengue Fever 2023 (updated 2026-12-21)
- Full text opened (cover, contents, chapters 1 to 9 and the start of chapter 10) from a copy hosted on aiims.edu. The cover identifies it as an NCVBDC / DGHS / Ministry of Health and Family Welfare document. NCVBDC's own site refused automated access (bot detection), so the canonical copy was **not** compared. Status stays `partially_verified` until a person compares the two copies.
- Chapters 10 to 13 (primary-care referral, nursing care, admission and discharge criteria) were not reached; extraction is incomplete. Queued.
- Written for clinicians. Patient-facing statements must be limited to what the evidence records say; clinician protocols (fluid regimens, transfusion, diagnostics) are out of scope for the assistant.
- **Doses are intentionally not extracted.** The guideline contains drug and fluid dose figures. Moreover, its adult chapter and its paediatric chapter give **different paracetamol dosing instructions** (different per-dose figure and frequency range). This internal inconsistency is a strong reason the assistant must never state doses. The validator rejects dose-like figures in evidence and in unreviewed assistant replies.
- The guideline discusses clinicians pausing aspirin or antiplatelet drugs in some situations. The assistant must never advise stopping or changing any medicine (evidence record `ev_ncvbdc_dengue_011`).
- Older NVBDCP dengue documents (2007/2014) exist; do not mix them with this 2023 edition.

## 112 / ERSS (updated 2026-12-21)
- The MHA ERSS page was opened and is `verified` for: 112 as the single national emergency number, state-centric deployment, multi-channel intake, dispatch to police, health, fire and other services. It says nothing about 108. The ERSS 2.0 guidelines PDF remains `partially_verified` (excerpt only).
