#!/usr/bin/env python3
"""Checks schemas/tools.json: valid JSON Schemas, safety invariants the backend contract must keep.
Exit 1 on any violation."""
import json
import pathlib
import sys

from jsonschema import Draft202012Validator

root = pathlib.Path(__file__).resolve().parent.parent
spec = json.loads((root / "schemas/tools.json").read_text(encoding="utf-8"))
errs = []
names = {t["name"] for t in spec["tools"]}

for t in spec["tools"]:
    try:
        Draft202012Validator.check_schema(t["input_schema"])
    except Exception as e:  # noqa: BLE001
        errs.append(f"{t['name']}: invalid input_schema: {e}")
    if t["input_schema"].get("additionalProperties") is not False:
        errs.append(f"{t['name']}: input_schema must set additionalProperties false")
    props = t["input_schema"].get("properties", {})
    # consent-gated tools must require a consent field fixed to true
    if t.get("requires_user_consent"):
        consent = [k for k in props if k.endswith("consent")]
        if not consent:
            errs.append(f"{t['name']}: requires_user_consent but no *_consent field")
        for k in consent:
            if props[k] != {"const": True}:
                errs.append(f"{t['name']}.{k}: must be const true")
            if k not in t["input_schema"].get("required", []):
                errs.append(f"{t['name']}.{k}: must be required")
    # no tool may carry dosage fields
    blob = json.dumps(t).lower()
    for bad in ("dosage", "mg_per", "frequency_per_day", "tablets_per_day"):
        if bad in blob:
            errs.append(f"{t['name']}: contains dosage field '{bad}'")

booking = next((t for t in spec["tools"] if t["name"] == "propose_booking"), None)
if not booking:
    errs.append("propose_booking missing")
else:
    if booking["output_schema"]["properties"]["status"] != {"const": "awaiting_user_confirmation"}:
        errs.append("propose_booking must only ever return awaiting_user_confirmation")

for forbidden in ("confirm_booking", "cancel_booking", "read_patient_history", "send_message_to_provider"):
    if forbidden in names:
        errs.append(f"{forbidden} must not be exposed to the model")
    if forbidden not in spec.get("not_exposed_to_the_model", []):
        errs.append(f"{forbidden} must be listed under not_exposed_to_the_model")

if errs:
    print("\n".join(errs))
    sys.exit(1)
print(f"tool contracts OK ({len(names)} tools)")
