# Dataset and evidence architecture

Status: implemented in `tools/` and `schemas/`; content awaiting clinical review. The **runtime** (chat server and widget) is described in [RUNTIME_ARCHITECTURE.md](RUNTIME_ARCHITECTURE.md).

## Goal
Synthetic, evidence-grounded, multilingual dataset for supervised experiments, RAG evaluation, intent classification, safety testing, and voice-agent testing. It is **not** an independently verified clinical knowledge base.

## Pipeline (each stage is a separate, auditable module)
1. **Source registry**: identify and verify legally accessible sources (WHO, ICMR, MoHFW, NCDC, NHM, STG, MedlinePlus, NHS, PubMed, official drug labels). Unverified = `unavailable`.
2. **Extraction**: extract facts with evidence ID, source ID, exact passage, page/section, population, date. Preserve warnings and tables; never drop qualifiers on chunking.
3. **Generation**: batches only from approved knowledge; unique IDs; manifest per batch.
4. **Clinical safety audit**: independent auditor prompt; failures preserved.
5. **Language and voice QA**: native reviewers; machine translation is never proof.
6. **Adversarial set**: kept separate; evaluation only, never positive training answers.
7. **Evaluation and release gates**: split by scenario family and source document (70/15/15) plus separate adversarial set.

## Dataset families (kept separate)
A education, B symptom intake, C safety/emergency, D medication info, E medication risk, F nutrition/prevention, G home care, H doctor discovery, I appointment intent, J multilingual/code-mixed, K voice/ASR, L adversarial, M misinformation, N source grounding.

## Data integrity controls
- Schema-validated JSONL, one object per line, unique IDs across batches.
- Approval flags default false; CI blocks unreviewed approvals.
- Provenance on every record; SHA-256 manifests per batch and release.
- Near-duplicate detection; related paraphrases/translations stay in one split.

## Runtime assistant boundaries (informs data design)
Tools return all provider, timing, and booking facts; the model never invents them. Booking requires explicit consent and user confirmation; `booking_status` stays `not_booked` in dataset records.

## Licensing
Record `license_or_usage_terms` per source. Do not redistribute source text where terms forbid it; store short locators and paraphrases, not bulk copies.
