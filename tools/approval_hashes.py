#!/usr/bin/env python3
"""Print the exact runtime model configuration and file hashes for a launch approval."""
import json
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
from vsai.modes import current_hashes, runtime_model_config  # noqa: E402

print(json.dumps({"model_config": runtime_model_config(), "artifacts": current_hashes()}, indent=2))
