"""Portable, integrity-checked backups for the local SQLite knowledge store.

Backups contain the database and a small manifest. They are recovery artifacts,
not encrypted archives; users should store them in a private location.
"""
from __future__ import annotations

import hashlib
import json
import os
from pathlib import Path
import sqlite3
import tempfile
import zipfile


FORMAT_VERSION = 1
DATABASE_MEMBER = "knowledge.db"
MANIFEST_MEMBER = "manifest.json"
MAX_DATABASE_BYTES = 256 * 1024 * 1024


def _sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def _integrity_check(path: Path) -> None:
    with sqlite3.connect(path) as db:
        result = db.execute("PRAGMA integrity_check").fetchone()
    if not result or result[0] != "ok":
        raise ValueError("Backup database failed SQLite integrity_check")


def create_backup(database_path: str | Path, backup_path: str | Path) -> dict[str, str]:
    """Create a consistent SQLite backup and atomically publish its ZIP archive."""
    source = Path(database_path)
    destination = Path(backup_path)
    if not source.is_file():
        raise FileNotFoundError(source)
    destination.parent.mkdir(parents=True, exist_ok=True)
    if source.resolve() == destination.resolve():
        raise ValueError("Backup destination must differ from database path")

    with tempfile.TemporaryDirectory(dir=destination.parent) as temp_dir:
        temp = Path(temp_dir)
        snapshot = temp / DATABASE_MEMBER
        archive_temp = temp / "backup.tmp"
        with sqlite3.connect(source) as source_db, sqlite3.connect(snapshot) as target_db:
            source_db.backup(target_db)
        _integrity_check(snapshot)
        digest = _sha256(snapshot)
        manifest = {
            "format_version": FORMAT_VERSION,
            "database_file": DATABASE_MEMBER,
            "sha256": digest,
        }
        with zipfile.ZipFile(archive_temp, "w", compression=zipfile.ZIP_DEFLATED) as archive:
            archive.write(snapshot, DATABASE_MEMBER)
            archive.writestr(MANIFEST_MEMBER, json.dumps(manifest, sort_keys=True, indent=2))
        os.replace(archive_temp, destination)
    return manifest


def _verified_member(backup_path: str | Path, temp_dir: Path) -> tuple[Path, dict[str, object]]:
    archive_path = Path(backup_path)
    with zipfile.ZipFile(archive_path, "r") as archive:
        names = archive.namelist()
        if set(names) != {DATABASE_MEMBER, MANIFEST_MEMBER} or len(names) != 2:
            raise ValueError("Backup archive has unexpected members")
        info = archive.getinfo(DATABASE_MEMBER)
        if info.file_size > MAX_DATABASE_BYTES:
            raise ValueError("Backup database exceeds the allowed size")
        manifest = json.loads(archive.read(MANIFEST_MEMBER))
        if manifest.get("format_version") != FORMAT_VERSION:
            raise ValueError("Unsupported backup format version")
        if manifest.get("database_file") != DATABASE_MEMBER:
            raise ValueError("Unexpected database member in manifest")
        database_bytes = archive.read(DATABASE_MEMBER)

    digest = hashlib.sha256(database_bytes).hexdigest()
    if digest != manifest.get("sha256"):
        raise ValueError("Backup SHA-256 does not match manifest")
    snapshot = temp_dir / DATABASE_MEMBER
    snapshot.write_bytes(database_bytes)
    _integrity_check(snapshot)
    return snapshot, manifest


def verify_backup(backup_path: str | Path) -> dict[str, object]:
    """Verify archive structure, content hash and SQLite integrity."""
    with tempfile.TemporaryDirectory() as temp_dir:
        _snapshot, manifest = _verified_member(backup_path, Path(temp_dir))
    return {"valid": True, **manifest}


def restore_backup(
    backup_path: str | Path,
    destination_path: str | Path,
    *,
    overwrite: bool = False,
) -> dict[str, object]:
    """Restore a verified database atomically; existing files require opt-in."""
    destination = Path(destination_path)
    if destination.exists() and not overwrite:
        raise FileExistsError(destination)
    destination.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=destination.parent) as temp_dir:
        snapshot, manifest = _verified_member(backup_path, Path(temp_dir))
        os.replace(snapshot, destination)
    return {"restored": True, "destination": str(destination), **manifest}
