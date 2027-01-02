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


def test_checker_detects_a_missing_heading_fragment(tmp_path, monkeypatch):
    (tmp_path / "guide.md").write_text("# Existing heading\n\n[ok](#existing-heading) [bad](#missing-heading)\n", encoding="utf-8")
    monkeypatch.setattr(check_docs, "ROOT", tmp_path)
    errs = check_docs.check_links()
    assert any("missing fragment" in e and "#missing-heading" in e for e in errs)
    assert not any("#existing-heading" in e for e in errs)


def test_checker_handles_duplicate_heading_slugs(tmp_path, monkeypatch):
    (tmp_path / "guide.md").write_text("# Details\n\n# Details\n\n[second](#details-1)\n", encoding="utf-8")
    monkeypatch.setattr(check_docs, "ROOT", tmp_path)
    assert check_docs.check_links() == []


def test_checker_supports_setext_heading_fragments(tmp_path, monkeypatch):
    (tmp_path / "guide.md").write_text("Setext title\n============\n\n[section](#setext-title)\n", encoding="utf-8")
    monkeypatch.setattr(check_docs, "ROOT", tmp_path)
    assert check_docs.check_links() == []


def test_index_requires_an_exact_markdown_link(tmp_path, monkeypatch):
    docs = tmp_path / "docs"
    adr = docs / "adr"
    adr.mkdir(parents=True)
    (docs / "README.md").write_text("Guide.md is mentioned in prose, but not linked.\n", encoding="utf-8")
    (docs / "Guide.md").write_text("# Guide\n", encoding="utf-8")
    (adr / "README.md").write_text("[Decision](decision.md)\n", encoding="utf-8")
    (adr / "decision.md").write_text("# Decision\n", encoding="utf-8")
    monkeypatch.setattr(check_docs, "ROOT", tmp_path)

    errs = check_docs.check_index()
    assert any("Guide.md is not linked" in e for e in errs)

    (docs / "README.md").write_text("[Guide](Guide.md)\n", encoding="utf-8")
    assert check_docs.check_index() == []


def test_tools_check_rejects_undocumented_and_headerless_scripts(tmp_path, monkeypatch):
    tools = tmp_path / "tools"
    docs = tmp_path / "docs"
    tools.mkdir()
    docs.mkdir()
    (docs / "TOOLS.md").write_text("headerless.py\nrun_demo.py\n", encoding="utf-8")
    (tools / "undocumented.py").write_text('"""Has a header but is not listed."""\n', encoding="utf-8")
    (tools / "headerless.py").write_text("print('no header')\n", encoding="utf-8")
    (tmp_path / "run_demo.py").write_text('"""Documented root script."""\n', encoding="utf-8")
    monkeypatch.setattr(check_docs, "ROOT", tmp_path)

    errs = check_docs.check_tools()
    assert any("undocumented.py is not described" in e for e in errs)
    assert any("headerless.py has no header docstring" in e for e in errs)
