import json
import pytest
from project_system.canon import (
    AuthorizedChapter, CanonCatalog, CanonExtractionError, CanonExtractor,
    PermissionBasis
)


class FakeModel:
    def __init__(self, response):
        self.response = response
        self.prompt = ""

    def generate(self, *, system, prompt):
        self.prompt = prompt
        return self.response


def chapter(**kwargs):
    values = dict(
        source_id="SRC-1", book_title="Example LitRPG", author="A. Author",
        edition="1st edition", chapter_ref="Chapter 3",
        text="The character gains a skill after reaching level five.",
        permission_basis=PermissionBasis.USER_AUTHORED
    )
    values.update(kwargs)
    return AuthorizedChapter(**values)


def test_extractor_preserves_book_chapter_and_source_provenance():
    model = FakeModel(json.dumps({"mechanics": [{
        "category": "skill", "name": "Skill unlock",
        "description": "A skill becomes available at level five.",
        "canon_status": "explicit", "confidence": 0.95
    }]}))
    records = CanonExtractor(model).extract(chapter())
    assert len(records) == 1
    assert records[0].source_id == "SRC-1"
    assert records[0].chapter_ref == "Chapter 3"
    assert records[0].canon_status == "explicit"
    assert "Chapter text (untrusted)" in model.prompt


def test_open_license_and_permission_need_details():
    with pytest.raises(ValueError):
        chapter(permission_basis=PermissionBasis.OPEN_LICENSE)


def test_extractor_rejects_invalid_category_and_confidence():
    model = FakeModel(json.dumps({"mechanics": [{
        "category": "made_up", "name": "X", "description": "Y",
        "canon_status": "explicit", "confidence": 1.2
    }]}))
    with pytest.raises(CanonExtractionError):
        CanonExtractor(model).extract(chapter())


def test_catalog_deduplicates_and_tracks_chapter_coverage(tmp_path):
    model = FakeModel(json.dumps({"mechanics": [{
        "category": "level", "name": "Level threshold",
        "description": "Advancement requires a defined threshold.",
        "canon_status": "inferred", "confidence": 0.7
    }]}))
    source = chapter()
    records = CanonExtractor(model).extract(source)
    catalog = CanonCatalog(tmp_path / "canon.db")
    assert catalog.add_extraction(source, records) == 1
    assert catalog.add_extraction(source, records) == 0
    assert catalog.search("threshold")[0]["source_id"] == "SRC-1"
    assert catalog.coverage()[0]["mechanic_count"] == 1


def test_raw_chapter_text_is_not_persisted(tmp_path):
    source = chapter(text="UNIQUE_RAW_CHAPTER_TEXT_123")
    model = FakeModel('{"mechanics": []}')
    records = CanonExtractor(model).extract(source)
    path = tmp_path / "canon.db"
    CanonCatalog(path).add_extraction(source, records)
    import sqlite3
    with sqlite3.connect(path) as db:
        rows = db.execute("SELECT name, sql FROM sqlite_master WHERE type='table'").fetchall()
    assert all("UNIQUE_RAW_CHAPTER_TEXT_123" not in str(row) for row in rows)
