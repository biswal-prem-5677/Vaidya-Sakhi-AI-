#!/usr/bin/env python3
"""Documentation checker (runs in CI).

Fails if: a relative link or image in any Markdown file does not resolve; a document in docs/ or docs/adr/ is not
linked from the docs index (docs/README.md or docs/adr/README.md); or a script in tools/ is not described in docs/TOOLS.md.
Usage: python tools/check_docs.py
"""
import pathlib
import re
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
SKIP_DIRS = {"node_modules", ".git", "__pycache__"}
LINK = re.compile(r"\[[^\]]*\]\(([^)\s]+)(?:\s+\"[^\"]*\")?\)|<img[^>]+src=\"([^\"]+)\"")


def md_files():
    for p in ROOT.rglob("*.md"):
        if not (set(p.relative_to(ROOT).parts) & SKIP_DIRS):
            yield p


def check_links():
    errs = []
    for f in md_files():
        text = re.sub(r"```.*?```", "", f.read_text(encoding="utf-8"), flags=re.S)  # ignore code blocks
        for m in LINK.finditer(text):
            target = (m.group(1) or m.group(2)).strip()
            if re.match(r"^(https?:|mailto:|#|tel:)", target):
                continue
            path = target.split("#")[0]
            if not path:
                continue
            if not (f.parent / path).resolve().exists():
                errs.append(f"{f.relative_to(ROOT)}: broken link -> {target}")
    return errs


def check_index():
    errs = []
    for folder, index in ((ROOT / "docs", ROOT / "docs/README.md"), (ROOT / "docs/adr", ROOT / "docs/adr/README.md")):
        text = index.read_text(encoding="utf-8")
        for p in sorted(folder.glob("*.md")):
            if p.name == "README.md":
                continue
            if p.name not in text:
                errs.append(f"{p.relative_to(ROOT)} is not listed in {index.relative_to(ROOT)}")
    return errs


def check_tools():
    text = (ROOT / "docs/TOOLS.md").read_text(encoding="utf-8")
    errs = []
    for p in sorted((ROOT / "tools").glob("*.py")) + [ROOT / "run_demo.py"]:
        if p.name not in text:
            errs.append(f"{p.relative_to(ROOT)} is not described in docs/TOOLS.md")
        elif not (p.read_text(encoding="utf-8").lstrip().startswith(('"""', "#!"))):
            errs.append(f"{p.relative_to(ROOT)} has no header docstring")
    return errs


def main():
    errs = check_links() + check_index() + check_tools()
    for e in errs:
        print("DOCS ERROR:", e)
    print(f"docs check: {len(errs)} problem(s)")
    return 1 if errs else 0


if __name__ == "__main__":
    sys.exit(main())
