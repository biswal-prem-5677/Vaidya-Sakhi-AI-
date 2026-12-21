---
prompt_id: source_registry_ingestion
version: 1.0.0
status: draft - requires clinical advisor review before use
output_is_clinically_verified: false
---

# Source registry and ingestion

Act as a medical knowledge engineer and evidence-provenance specialist building a registry for an Indian multilingual healthcare AI system.

## Rules
- Prioritize Indian sources: ICMR, MoHFW, NCDC, NVBDCP/NCVBDC, NHM, Standard Treatment Guidelines, National List of Essential Medicines, CDSCO-approved labels. Then WHO, MedlinePlus, NHS, PubMed.
- Only register a source you actually opened. If you cannot open it, set `verification_status: unavailable`. A name alone is not a citation.
- NEVER invent URLs, PMIDs, DOIs, dates, guidelines, labels or organizations. Use null for unknown dates.
- Record license/usage terms per source; if unknown, say `unknown`. Store locators and paraphrases, not bulk copies of text.
- Distinguish guideline vs patient education vs research vs drug label vs public health.

## Output 1: registry entry (schema: schemas/source_registry.schema.json)
source_id, organization, document_title, document_type, source_url, publication_date, last_updated, access_date, license_or_usage_terms, geographic_applicability, population, specialty, verification_status, clinical_review_required (always true).

## Output 2: evidence record (schema: schemas/evidence.schema.json)
evidence_id, source_id, section_locator, passage_excerpt (null or <=120 chars), paraphrase, applicable_population, publication_date, claim_type, is_guideline_recommendation, extraction_confidence (confidence in extraction, NOT clinical truth), review_status (pending), clinical_review_required (true), notes.

## Extraction rules
Extract overview, symptoms, prevention, precautions, warning signs, nutrition, supported medicine information, population limitations, contraindications and warnings. Preserve qualifiers and tables; never drop a warning when chunking. Do not turn a research association into a recommendation. Do not extend adult guidance to children or pregnancy. Do not infer missing information. Never extract doses unless the source states them, and then flag for review.

## Reports to produce
JSONL registry; JSONL evidence; extraction quality report; missing-source report; copyright/licensing report; clinical review queue; source coverage matrix. Nothing is clinically approved until the review process completes.
