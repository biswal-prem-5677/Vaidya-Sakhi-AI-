#!/usr/bin/env python3
"""Documentation checker (runs in CI).

Fails if: a relative link or image in any Markdown file does not resolve (including local heading fragments);
a document in docs/ or docs/adr/ is not linked from its exact docs index; or a script in tools/ is not described
in docs/TOOLS.md.
Usage: python tools/check_docs.py
"""
import html
import pathlib
import re
import sys
from urllib.parse import unquote, urlsplit

ROOT = pathlib.Path(__file__).resolve().parent.parent
SKIP_DIRS = {"node_modules", ".git", "__pycache__"}
LINK = re.compile(r"\[[^\]]*\]\(([^)\s]+)(?:\s+\"[^\"]*\")?\)|<img[^>]+src=\"([^\"]+)\"")


def md_files():
    for p in ROOT.rglob("*.md"):
        if not (set(p.relative_to(ROOT).parts) & SKIP_DIRS):
            yield p


def _link_targets(text):
    """Return Markdown and image destinations, excluding fenced code examples."""
    text = re.sub(r"\x60{3}.*?\x60{3}", "", text, flags=re.S)
    return [(m.group(1) or m.group(2)).strip() for m in LINK.finditer(text)]


def _local_target(source, target):
    """Resolve a local link to its destination and decoded fragment; return None for external URLs."""
    parts = urlsplit(target)
    if parts.scheme or parts.netloc:
        return None
    path = unquote(parts.path)
    fragment = unquote(parts.fragment)
    destination = source if not path else (source.parent / path).resolve()
    return destination, fragment


def _heading_slug(text):
    text = re.sub(r"\[([^\]]+)\]\([^)]+\)", r"\1", text)
    text = re.sub(r"\x60([^\x60]*)\x60", r"\1", text)
    text = re.sub(r"<[^>]+>", "", text)
    text = html.unescape(text).strip().lower()
    text = re.sub(r"[^\w\- ]", "", text, flags=re.UNICODE)
    return re.sub(r"\s+", "-", text)


def _markdown_anchors(path):
    anchors = set()
    counts = {}
    content = path.read_text(encoding="utf-8")
    content = re.sub(r"\x60{3}.*?\x60{3}", "", content, flags=re.S)
    lines = content.splitlines()
    for index, line in enumerate(lines):
        match = re.match(r"^ {0,3}#{1,6}\s+(.+?)\s*#*\s*$", line)
        heading = match.group(1) if match else None
        if heading is None and line.strip() and index + 1 < len(lines):
            if re.match(r"^ {0,3}(?:=+|-+)\s*$", lines[index + 1]):
                heading = line.strip()
        if heading is not None:
            slug = _heading_slug(heading)
            if slug:
                count = counts.get(slug, 0)
                anchors.add(slug if count == 0 else f"{slug}-{count}")
                counts[slug] = count + 1
    anchors.update(re.findall(r"""\bid\s*=\s*["']([^"']+)["']""", content, flags=re.I))
    anchors.update(re.findall(r"""\bname\s*=\s*["']([^"']+)["']""", content, flags=re.I))
    return anchors


def _html_anchors(path):
    content = path.read_text(encoding="utf-8")
    return set(html.unescape(x) for x in re.findall(r"""\bid\s*=\s*["']([^"']+)["']""", content, flags=re.I))


def _fragment_exists(path, fragment):
    if not fragment:
        return True
    if path.suffix.lower() in {".md", ".markdown"}:
        return fragment in _markdown_anchors(path)
    if path.suffix.lower() in {".html", ".htm"}:
        return fragment in _html_anchors(path)
    return True


def check_links():
    errs = []
    for f in md_files():
        for target in _link_targets(f.read_text(encoding="utf-8")):
            resolved = _local_target(f, target)
            if resolved is None:
                continue
            path, fragment = resolved
            if not path.exists():
                errs.append(f"{f.relative_to(ROOT)}: broken link -> {target}")
            elif fragment and not _fragment_exists(path, fragment):
                errs.append(f"{f.relative_to(ROOT)}: missing fragment -> {target}")
    return errs


def check_index():
    errs = []
    for folder, index in ((ROOT / "docs", ROOT / "docs/README.md"), (ROOT / "docs/adr", ROOT / "docs/adr/README.md")):
        targets = [_local_target(index, target) for target in _link_targets(index.read_text(encoding="utf-8"))]
        linked = {path.resolve() for item in targets if item is not None for path, _ in [item] if path.exists()}
        for p in sorted(folder.glob("*.md")):
            if p.name != "README.md" and p.resolve() not in linked:
                errs.append(f"{p.relative_to(ROOT)} is not linked from {index.relative_to(ROOT)}")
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
