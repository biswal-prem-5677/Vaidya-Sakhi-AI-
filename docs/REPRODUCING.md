# Reproducible workflow

```bash
pip install jsonschema
python tools/build_schemas.py                       # regenerate schemas from taxonomy
python tools/validate_records.py --check-schemas
python tools/validate_records.py --sources sources/source_registry.jsonl
python tools/validate_records.py --evidence sources/evidence.jsonl
python tools/validate_records.py data/batches/*.jsonl
python tools/dedupe.py data/batches/*.jsonl
python tools/split_dataset.py data/splits data/batches/*.jsonl
python tools/manifest.py data/batches/*.jsonl > data/manifest.json
python tools/release_gate.py data/batches/*.jsonl
```
Generation order: approve schema and policy -> verify sources -> extract evidence -> pilot batch (<=50 records, one domain) -> audit -> clinician review -> scale only if pilot passes. Pin prompt versions and record model and date per batch.
