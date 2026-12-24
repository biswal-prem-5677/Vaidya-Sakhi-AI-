#!/usr/bin/env python3
"""One command to try the assistant locally in STAGING mode.

  python run_demo.py            demo model, no API key needed (safety layers are real, answers are not)
  python run_demo.py --live     real model: needs ANTHROPIC_API_KEY and VSAI_MODEL in your environment

Binds to 127.0.0.1 only. Never use this for real patients: staging labels every reply as a test version.
"""
import argparse
import os
import pathlib
import sys
import threading
import webbrowser

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--live", action="store_true", help="use the real model (needs ANTHROPIC_API_KEY and VSAI_MODEL)")
    ap.add_argument("--port", type=int, default=8000)
    ap.add_argument("--no-browser", action="store_true")
    a = ap.parse_args()
    os.environ["VSAI_MODE"] = "staging"
    if a.live:
        missing = [k for k in ("ANTHROPIC_API_KEY", "VSAI_MODEL") if not os.environ.get(k)]
        if missing:
            print("Missing environment variables: " + ", ".join(missing), file=sys.stderr)
            return 2
        os.environ["VSAI_LLM"] = "anthropic"
    else:
        os.environ["VSAI_LLM"] = "demo"
    try:
        import uvicorn
        import fastapi  # noqa: F401
    except ImportError:
        print("Install dependencies first:  pip install -r requirements.txt", file=sys.stderr)
        return 2
    url = f"http://127.0.0.1:{a.port}/demo"
    print(f"\nStaging demo ({'LIVE model' if a.live else 'stand-in model, no API key'}) at {url}\nPress Ctrl+C to stop.\n")
    if not a.no_browser:
        threading.Timer(1.5, lambda: webbrowser.open(url)).start()
    uvicorn.run("vsai.app:app", host="127.0.0.1", port=a.port, log_level="info", server_header=False)
    return 0


if __name__ == "__main__":
    sys.exit(main())
