import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))

import check_docs  # noqa: E402


def test_docs_are_consistent():
    assert check_docs.main() == 0


def test_checker_detects_a_broken_link(tmp_path, monkeypatch):
    (tmp_path / "docs").mkdir()
    (tmp_path / "a.md").write_text("[x](missing.md) and [ok](docs)", encoding="utf-8")
    monkeypatch.setattr(check_docs, "ROOT", tmp_path)
    errs = check_docs.check_links()
    assert any("missing.md" in e for e in errs) and not any("docs" in e.split("->")[-1] for e in errs)
