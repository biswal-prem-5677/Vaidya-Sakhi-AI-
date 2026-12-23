# Regulatory and certification roadmap (v0.1 draft)

**This is not legal or regulatory advice.** It was prepared on 2026-12-23 from *secondary* sources (law-firm and consultancy summaries). No primary text (CDSCO PDF, DPDP Rules gazette, NHA documents) was opened in full. A qualified Indian regulatory consultant and a healthcare/data-protection lawyer must confirm every item before any decision or government submission.

Label key: **[S]** seen in secondary sources this session; **[M]** from memory, NOT verified this session; **[I]** internal project fact.

## 1. The decision that determines everything: intended use

Whether Vaidya Sakhi is regulated as a medical device depends on its *intended purpose and claims*, not on the technology.

- **[S]** CDSCO issued its final *Guidance Document on Medical Device Software* (Doc No. CDSCO/MD/GD/MDSW/01/2026) on 21 July 2026 under the Medical Devices Rules 2017. It covers standalone software (SaMD), AI-enabled software, and states that not all health software is a medical device. Risk classes are A to D. Classification turns on the medical purpose, how significant the information is for clinical decisions, and the severity of the condition. (Seen via Nishith Desai Associates, Emergo by UL, Conventus Law summaries. The October 2025 draft was summarized by Cyril Amarchand Mangaldas and others.)
- Features that **look like triage or diagnosis** (ranking possible conditions, deciding urgency for an individual, telling someone what to do about their medicine) push a product toward medical-device status. The current design deliberately avoids diagnosis, ranked conditions, dosing and treatment advice (see `docs/SAFETY_POLICY.md`).
- Open question for the consultant: do **emergency warning-sign recognition** and the **urgency categories** count as a medical purpose? Options: (A) keep them as static, published red-flag education with fixed advice, or (B) accept SaMD status and regulate accordingly. This must be decided and documented in `docs/INTENDED_USE.md` before further build-out.

### Track A: health information and navigation service
Aims to stay outside the device definition. Still requires: written classification rationale (ideally confirmed by CDSCO or a regulatory opinion), DPDP compliance, security audit, accessibility, content governance, clinical content review, and strict claims discipline (never "AI doctor", "diagnosis", "treatment").

### Track B: Software as a Medical Device
If any feature is a medical purpose. **[M]** Expect: Medical Devices Rules 2017 licensing for the assigned class, a quality management system (ISO 13485), software lifecycle (IEC 62304), risk management (ISO 14971, hazard log started in `risk/hazard_log.json`), usability engineering (IEC 62366-1), clinical evaluation or performance validation, AI-specific lifecycle controls, and post-market surveillance. Much heavier and slower. Class must be assigned by a consultant, not assumed.

## 2. Data protection
- **[S]** DPDP Rules 2025 were notified 13-14 November 2025 (sources differ on the day). Phased: institutional provisions immediate; consent-manager rules about November 2026; remaining substantive duties (notices, consent, security safeguards, breach reporting, retention, children's data with verifiable parental consent) about **13 May 2027**. One source places Significant Data Fiduciary duties (DPIA, audits) at the same date.
- Implication: health data is among the most sensitive data a fiduciary can hold. Design now for purpose-limited consent, short retention, no unnecessary logging of conversations, breach readiness and parental consent for minors. Product decision: adults and caregivers only, minors through a guardian.
- **[M]** CERT-In directions (2022): incident reporting within a short window and log retention rules. Verify current text.

## 3. ABDM (Ayushman Bharat Digital Mission) integration
- **[S]** Path: ABDM sandbox registration, functional validation of the milestones that apply (M1 ABHA identity, M2 health information provider, M3 health information user) by an NHA-authorized third party, a web application security audit (WASA) by a CERT-In empanelled agency plus safe-to-host certificate, then NHA production credentials. Certification attaches to the software.
- Open question: an information chatbot may need only a subset (for example ABHA login) or nothing at all. Confirm applicable milestones with NHA before building. Do not build M2/M3 speculatively.

## 4. Other items to verify **[M]**
Telemedicine Practice Guidelines 2020 (only a registered practitioner may prescribe or counsel; confirm the position on AI); NMC rules; ICMR Ethical Guidelines for AI in Biomedical Research and Healthcare (2023); GIGW 3.0 and accessibility rules for government portals; MeitY cloud empanelment and data-residency expectations; STQC testing; GeM procurement and empanelment routes; Bhashini language-service integration; ISO/IEC 27001 and ISO/IEC 42001 (AI management); Consumer Protection Act exposure; clinical establishment and advertising rules for health claims.

## 5. Phased plan
| Phase | Goal | Exit criteria | Owner |
|---|---|---|---|
| 0 Foundations | Governed repo, schemas, validators, CI, evidence base, safety policy | Done for v0.5 | Project |
| 1 Regulatory strategy | Intended-use statement, Track A vs B decision, written classification rationale | Consultant memo on file; `docs/INTENDED_USE.md` approved | Owner + consultant + lawyer |
| 2 Clinical governance | Clinical advisory board, content approval process, hazard analysis review | Named clinicians sign policy, hazard log, pilot spec | Clinicians |
| 3 Content and language | Verified India-specific source base; native review per language | Coverage matrix targets met; reviews recorded | Clinicians + linguists |
| 4 Production engineering | Backend, deterministic emergency layer, tool servers, monitoring, incident response, kill switch | Readiness gates for engineering all `done` | Engineers |
| 5 Privacy and security | DPIA, consent flows, retention, VAPT, WASA, hosting in compliant cloud | Audit reports on file | Security + legal |
| 6 Validation | Prospective evaluation with ethics approval, multilingual and voice testing, red-team | Pre-set safety thresholds met; no hard fails | Clinicians + QA |
| 7 Certification and pilot | Applicable approvals (CDSCO if Track B, ABDM milestones if applicable), pilot with a health department | Written approvals; pilot agreement | Owner |
| 8 Post-market | Monitoring, incident reporting, update control | Procedures operating | Operations |

Progress is tracked in `docs/readiness/gates.json` and printed by `python tools/readiness_report.py`.

## 6. What an engineer or an AI cannot do for you
Decide intended use or class; obtain approvals; sign clinical content; hold professional liability; conduct ethics-approved studies; empanel with CERT-In or NHA; certify security; provide legal opinions. This repo prepares the evidence for those steps. It does not replace them.

## 7. Selling to government
Treat this as a procurement and assurance process. Expect requests for: regulatory classification evidence, clinical validation results, security audit and hosting certificates, data-protection documentation, language and accessibility evidence, uptime and incident commitments, indemnity and insurance, and references from a pilot. **[M]** Exact empanelment and tender routes differ by department and must be verified with the target agency.
