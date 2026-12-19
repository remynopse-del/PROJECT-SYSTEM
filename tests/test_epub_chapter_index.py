from __future__ import annotations

import hashlib
import json
import sys
import zipfile
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
from epub_chapter_index import index_epub, safe_member  # noqa: E402


def make_epub(path: Path) -> None:
    container = """<?xml version="1.0"?>
    <container xmlns="urn:oasis:names:tc:opendocument:xmlns:container">
      <rootfiles><rootfile full-path="OPS/package.opf"/></rootfiles>
    </container>"""
    opf = """<?xml version="1.0"?>
    <package xmlns="http://www.idpf.org/2007/opf">
      <metadata xmlns:dc="http://purl.org/dc/elements/1.1/">
        <dc:title>Test Book</dc:title><dc:creator>Test Author</dc:creator>
      </metadata>
      <manifest>
        <item id="c1" href="chapter1.xhtml" media-type="application/xhtml+xml"/>
        <item id="toc" href="toc.xhtml" media-type="application/xhtml+xml"/>
        <item id="c1copy" href="chapter1-copy.xhtml" media-type="application/xhtml+xml"/>
      </manifest>
      <spine><itemref idref="toc"/><itemref idref="c1"/><itemref idref="c1copy"/></spine>
    </package>"""
    with zipfile.ZipFile(path, "w") as archive:
        archive.writestr("META-INF/container.xml", container)
        archive.writestr("OPS/package.opf", opf)
        archive.writestr("OPS/toc.xhtml", "<html><body><h1>Chapter 1: Training</h1></body></html>")
        archive.writestr("OPS/chapter1.xhtml", "<html><head><title>Chapter 1: Training</title></head><body><h1>Training</h1><p>Unique chapter body.</p></body></html>")
        archive.writestr("OPS/chapter1-copy.xhtml", "<html><head><title>Chapter 1: Training</title></head><body><h1>Training</h1><p>Short duplicate.</p></body></html>")


def test_safe_member_normalizes_internal_path() -> None:
    assert safe_member("OPS", "Text/part.xhtml#section") == "OPS/Text/part.xhtml"


@pytest.mark.parametrize("href", ["../outside.xhtml", "%2e%2e/outside.xhtml", "/absolute.xhtml", "https://example.com/book.xhtml", r"..\outside.xhtml"])
def test_safe_member_rejects_unsafe_paths(href: str) -> None:
    with pytest.raises(ValueError):
        safe_member("OPS", href)


def test_indexer_uses_spine_and_deduplicates_chapter_headings(tmp_path: Path) -> None:
    epub = tmp_path / "sample.epub"
    make_epub(epub)
    result = index_epub(str(epub))
    assert result["title"] == "Test Book"
    assert result["creator"] == "Test Author"
    assert result["spine_document_count"] == 3
    assert result["numbered_chapter_count"] == 1
    assert result["chapters"][0]["number"] == 1
    assert result["chapters"][0]["title"] == "Training"
    assert result["chapters"][0]["href"] == "OPS/chapter1.xhtml"
    assert result["sha256"] == hashlib.sha256(epub.read_bytes()).hexdigest()
    assert result["contains_full_text"] is False
    assert "Unique chapter body" not in json.dumps(result)


def test_indexer_rejects_corrupt_zip(tmp_path: Path) -> None:
    bad = tmp_path / "not-an-epub.epub"
    bad.write_bytes(b"not a zip archive")
    with pytest.raises(zipfile.BadZipFile):
        index_epub(str(bad))
