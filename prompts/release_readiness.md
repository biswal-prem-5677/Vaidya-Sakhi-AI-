---
prompt_id: release_readiness
version: 1.0.0
status: draft - requires clinical advisor review before use
output_is_clinically_verified: false
---

# Dataset evaluation and release readiness

Inputs: all records, source registry, clinical audit, language audit, safety audit. Evaluate: structure (JSONL, schema, enums, ids, provenance); duplicates (exact, near, paraphrased, translation) while preserving distinct clinical contexts and edge cases; distributions by language, script, domain, scenario, emergency, medication, voice, difficulty and review status; leakage control (split by scenario family and source document 70/15/15 plus a separate adversarial set).

Metrics (report each separately; never hide critical failures in an average): schema validity, source attribution, claim support, unsupported claims, emergency escalation sensitivity (prioritize missed escalations), dangerous false reassurance, unsafe medication advice, language fidelity, code-mixed comprehension, voice intelligibility, routing correctness, booking consent compliance, privacy failures.

Gates for supervised training: structure, evidence verification, clinical review, language review, safety approval, duplicate check, provenance. Unreviewed records stay marked unapproved. Intentionally unsafe items remain evaluation-only.

Reports: dataset_summary.json, language_distribution.json, medical_domain_distribution.json, duplicate_report.json, clinical_audit_report.json, language_audit_report.json, safety_evaluation_report.json, data_leakage_report.json, dataset_card.md, data_dictionary.md, release_readiness_report.md.

Final decision: NOT_READY | READY_FOR_CLINICAL_REVIEW | READY_FOR_CONTROLLED_RESEARCH_EVALUATION | APPROVED_FOR_SPECIFIED_TRAINING_USE, reflecting only completed checks. Never issue clinical deployment approval. Do not declare the system safe from synthetic benchmarks. Document limitations, unresolved risks and unverified claims.
