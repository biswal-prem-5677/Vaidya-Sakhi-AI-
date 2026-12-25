# Dataset splitting

Goal: no scenario, paraphrase or translation of the same scenario, and no records resting on the same source, can sit in both training and test data.

## Method (`tools/split_dataset.py`)
- Records are grouped with union-find: records sharing a `scenario_family_id`, **or** any `evidence.source_ids` value, end up in one group.
- Each group is hashed with a fixed salt into train 70 percent, validation 15 percent, test 15 percent.
- `adversarial_unsafe` records always go to a separate `adversarial_eval` set and never to training; they are evaluation material, not positive answers.
- Output: `train.jsonl`, `validation.jsonl`, `test.jsonl`, `adversarial_eval.jsonl` and `leakage_report.json`. The tool exits non-zero if any group straddles splits.

## Caveats
- Grouping by shared source can merge most records into one group when few sources exist. The 42-record pilot is dominated by a few sources, so its splits are **not meaningful**; treat them as a mechanism test.
- A record in `train` still needs `approved_for_training` true and passing release gates before it may be used ([`tools/release_gate.py`](../tools/release_gate.py)). Splits are not approvals.
- Keep provenance with every record so a withdrawn source can be traced.

```bash
python tools/split_dataset.py data/splits data/batches/pilot_v0_1.jsonl
```
