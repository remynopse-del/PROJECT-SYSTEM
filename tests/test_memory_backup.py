import json
import sqlite3
import zipfile

import pytest

from project_system.memory_backup import (
    create_backup,
    restore_backup,
    verify_backup,
)


def make_database(path):
    with sqlite3.connect(path) as db:
        db.execute("CREATE TABLE claims (claim_id TEXT PRIMARY KEY, text TEXT)")
        db.execute("INSERT INTO claims VALUES ('c1', 'persistent research note')")


def test_backup_verifies_and_restores_database(tmp_path):
    source = tmp_path / "knowledge.db"
    archive = tmp_path / "knowledge-backup.zip"
    restored = tmp_path / "restored.db"
    make_database(source)

    manifest = create_backup(source, archive)
    assert verify_backup(archive)["valid"] is True
    assert manifest["sha256"]

    restore_backup(archive, restored)
    with sqlite3.connect(restored) as db:
        assert db.execute("SELECT text FROM claims WHERE claim_id='c1'").fetchone()[0] == "persistent research note"


def test_restore_requires_explicit_overwrite(tmp_path):
    source = tmp_path / "knowledge.db"
    archive = tmp_path / "backup.zip"
    make_database(source)
    create_backup(source, archive)
    with pytest.raises(FileExistsError):
        restore_backup(archive, source)


def test_tampered_backup_is_rejected(tmp_path):
    source = tmp_path / "knowledge.db"
    archive = tmp_path / "backup.zip"
    make_database(source)
    create_backup(source, archive)

    tampered = tmp_path / "tampered.zip"
    with zipfile.ZipFile(archive) as original:
        database = original.read("knowledge.db") + b"tamper"
        manifest = json.loads(original.read("manifest.json"))
    with zipfile.ZipFile(tampered, "w") as changed:
        changed.writestr("knowledge.db", database)
        changed.writestr("manifest.json", json.dumps(manifest))
    with pytest.raises(ValueError, match="SHA-256"):
        verify_backup(tampered)


def test_archive_with_unexpected_members_is_rejected(tmp_path):
    archive = tmp_path / "bad.zip"
    with zipfile.ZipFile(archive, "w") as bad:
        bad.writestr("../outside", "bad")
    with pytest.raises(ValueError, match="unexpected members"):
        verify_backup(archive)
