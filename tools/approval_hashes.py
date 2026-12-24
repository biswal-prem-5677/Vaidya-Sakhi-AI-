#!/usr/bin/env python3
"""Prints the SHA-256 of every file a launch approval must cover (paste into approvals/launch_approval.json)."""
import json
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
from vsai.modes import current_hashes  # noqa: E402

print(json.dumps(current_hashes(), indent=2))
