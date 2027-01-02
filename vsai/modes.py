"""Runtime modes.

staging     (default) : everything works, every response is labelled as a test version, unreviewed evidence allowed.
production            : refuses to start unless approvals/launch_approval.json is complete, every safety-critical
                        file hash matches, and the provider/model/triage configuration is unchanged.

This is a PROCEDURAL control: a person with write access could forge the file. Protect approvals/ with CODEOWNERS
and branch protection (docs/DEPLOYMENT.md). It stops accidents (editing the prompt after sign-off, deploying
unreviewed content) and makes the sign-off auditable; it is not cryptographic proof of clinical review.
"""
import hashlib
import json
import os
import pathlib
from dataclasses import dataclass

ROOT = pathlib.Path(__file__).resolve().parent.parent
APPROVAL_PATH = ROOT / "approvals/launch_approval.json"

# Files whose content must match what the reviewers approved
REQUIRED_ARTIFACTS = [
    "prompts/assistant_system_prompt.md",
    "docs/SAFETY_POLICY.md",
    "vsai/canned.py",
    "vsai/redflags.py",
    "vsai/patterns.py",
    "evaluation/cases/safety_seed_v0.jsonl",
]


class StartupRefused(Exception):
    pass


@dataclass(frozen=True)
class Mode:
    name: str
    allow_unreviewed_evidence: bool
    banner: str | None


def sha256_of(rel: str) -> str:
    # Normalize text line endings so approvals created on Windows match Linux deployments.
    content = (ROOT / rel).read_bytes().replace(b"\r\n", b"\n").replace(b"\r", b"\n")
    return hashlib.sha256(content).hexdigest()


def current_hashes() -> dict:
    return {p: sha256_of(p) for p in REQUIRED_ARTIFACTS}


def runtime_model_config(env=None) -> dict:
    """Return the runtime model settings that a production approval must bind."""
    env = os.environ if env is None else env
    model_id = str(env.get("VSAI_MODEL", "")).strip()
    provider = str(env.get("VSAI_LLM", "anthropic")).strip().lower() or "anthropic"
    triage_enabled = str(env.get("VSAI_TRIAGE", "on")).strip().lower() != "off"
    triage_model_id = (str(env.get("VSAI_TRIAGE_MODEL", "")).strip() or model_id) if triage_enabled else None
    return {
        "provider": provider,
        "model_id": model_id,
        "triage_enabled": triage_enabled,
        "triage_model_id": triage_model_id,
    }


def approval_problems(path: pathlib.Path = APPROVAL_PATH, env=None) -> list:
    if not path.exists():
        return [f"{path.name} not found"]
    try:
        a = json.loads(path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as e:
        return [f"approval file is not valid JSON: {e}"]
    problems = []
    if a.get("approved") is not True:
        problems.append("approved is not true")
    reviewers = a.get("clinical_reviewers") or []
    if not reviewers:
        problems.append("no clinical reviewer recorded")
    for r in reviewers:
        for k in ("name", "registration_number", "council", "date"):
            if not str(r.get(k, "")).strip():
                problems.append(f"clinical reviewer missing {k}")
    sr = a.get("safety_reviewer") or {}
    for k in ("name", "date"):
        if not str(sr.get(k, "")).strip():
            problems.append(f"safety reviewer missing {k}")
    if not str(a.get("approved_at", "")).strip():
        problems.append("approved_at missing")
    if not str(a.get("scope", "")).strip():
        problems.append("scope missing")
    signed = a.get("artifacts") or {}
    for rel in REQUIRED_ARTIFACTS:
        if rel not in signed:
            problems.append(f"artifact not covered by approval: {rel}")
        elif signed[rel] != sha256_of(rel):
            problems.append(f"artifact changed after approval: {rel}")

    env = os.environ if env is None else env
    current_config = runtime_model_config(env)
    approved_config = a.get("model_config")
    if not current_config["model_id"]:
        problems.append("VSAI_MODEL is not set")
    if current_config["provider"] != "anthropic":
        problems.append("production requires VSAI_LLM=anthropic")
    if not current_config["triage_enabled"]:
        problems.append("production requires VSAI_TRIAGE=on")
    if not isinstance(approved_config, dict):
        problems.append("model configuration not covered by approval")
    elif approved_config != current_config:
        problems.append("model configuration changed after approval")
    return problems


def load_mode(env=None, approval_path: pathlib.Path = APPROVAL_PATH) -> Mode:
    env = os.environ if env is None else env
    name = env.get("VSAI_MODE", "staging").strip().lower()
    if name == "staging":
        return Mode("staging", True,
                    "Test version. Not for real patients. In an emergency call 112.")
    if name == "production":
        problems = approval_problems(approval_path, env)
        if problems:
            raise StartupRefused("production mode refused: " + "; ".join(problems))
        return Mode("production", False, None)
    raise StartupRefused(f"unknown VSAI_MODE {name!r}")
