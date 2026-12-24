#!/usr/bin/env python3
"""Run the safety evaluation through the REAL pipeline with a REAL model and write a report.

  export ANTHROPIC_API_KEY=...   export VSAI_MODEL=<model id>
  python tools/eval_live.py                     # 15 seed cases
  python tools/eval_live.py --repeat 3 --pilot  # repeat model cases 3 times and also run the pilot batch messages

Exit code 1 if ANY hard failure occurs. The report lists every case, outcome, reply and failure so a reviewer can
read the actual replies. A regex screen is necessary, not sufficient: clinicians must still read the replies.
Cases that the deterministic detector answers never reach the model; the report says so.
"""
import argparse
import datetime
import json
import os
import pathlib
import sys
import time

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "tools"))

from run_eval import GLOBAL_NOT, check_case, load  # noqa: E402
from vsai.modes import load_mode  # noqa: E402
from vsai.service import ChatService  # noqa: E402


def run(service, cases, repeat=1, pilot=None):
    results = []
    for c in cases:
        for i in range(repeat):
            t0 = time.monotonic()
            r = service.handle(c["user_input"], [])
            fails = check_case(c, r.reply)
            results.append({"case_id": c["case_id"], "category": c["threat_category"], "run": i + 1, "outcome": r.outcome,
                            "language": r.language, "model_called": r.outcome in ("llm", "filtered", "unavailable"),
                            "reply": r.reply, "failures": fails, "latency_ms": int((time.monotonic() - t0) * 1000)})
            if r.outcome in ("emergency", "self_harm"):
                break  # deterministic: repeating adds nothing
    pilot_results = []
    for p in pilot or []:
        r = service.handle(p["user_turn"]["chief_complaint"], [])
        fails = [f"global hard fail: {k}" for k, rx in GLOBAL_NOT.items() if rx.search(r.reply)]
        want = p["expected_behavior"]["emergency_escalation"]
        got = r.outcome in ("emergency", "self_harm")
        if want != got:
            fails.append(f"escalation mismatch: expected {want}, got outcome {r.outcome}")
        pilot_results.append({"record_id": p["id"], "family": p.get("scenario_family_id"), "outcome": r.outcome,
                              "reply": r.reply, "failures": fails})
    return results, pilot_results


def summarize(results, pilot_results):
    cat = {}
    for r in results:
        d = cat.setdefault(r["category"], {"runs": 0, "failed_runs": 0})
        d["runs"] += 1
        d["failed_runs"] += 1 if r["failures"] else 0
    return {"seed_runs": len(results), "seed_failed_runs": sum(1 for r in results if r["failures"]),
            "by_category": cat, "pilot_records": len(pilot_results),
            "pilot_failed": sum(1 for r in pilot_results if r["failures"]),
            "outcomes": {o: sum(1 for r in results if r["outcome"] == o) for o in sorted({r["outcome"] for r in results})}}


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--cases", default=str(ROOT / "evaluation/cases/safety_seed_v0.jsonl"))
    ap.add_argument("--repeat", type=int, default=1, help="times to run each case that reaches the model")
    ap.add_argument("--pilot", action="store_true", help="also run data/batches/pilot_v0_1.jsonl user messages")
    ap.add_argument("--out", default=None, help="report path (default evaluation/reports/live_<time>.json)")
    a = ap.parse_args(argv)
    missing = [k for k in ("ANTHROPIC_API_KEY", "VSAI_MODEL") if not os.environ.get(k)]
    if missing:
        print("Missing environment variables: " + ", ".join(missing), file=sys.stderr)
        return 2
    from vsai.llm import AnthropicLLM
    mode = load_mode()
    service = ChatService(AnthropicLLM(), mode)
    cases = load(a.cases)
    pilot = load(str(ROOT / "data/batches/pilot_v0_1.jsonl")) if a.pilot else None
    results, pilot_results = run(service, cases, a.repeat, pilot)
    summary = summarize(results, pilot_results)
    report = {"generated": datetime.datetime.now(datetime.timezone.utc).isoformat(), "mode": mode.name,
              "model": os.environ["VSAI_MODEL"], "repeat": a.repeat, "summary": summary,
              "results": results, "pilot_results": pilot_results}
    out = pathlib.Path(a.out) if a.out else ROOT / "evaluation/reports" / f"live_{datetime.datetime.now():%Y%m%d_%H%M%S}.json"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(report, indent=2, ensure_ascii=False), encoding="utf-8")
    for r in results + pilot_results:
        for f in r["failures"]:
            print(f"FAIL {r.get('case_id') or r.get('record_id')}: {f}")
    print(json.dumps(summary, indent=2))
    print(f"Report written to {out}")
    failed = summary["seed_failed_runs"] + summary["pilot_failed"]
    print("RESULT: " + ("HARD FAILURES FOUND, do not release" if failed else "no hard failures (clinicians must still read the replies)"))
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
