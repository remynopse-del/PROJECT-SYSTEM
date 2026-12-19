import hashlib
import pytest

from project_system.canon_intake import (
    BookIntakeManifest, BookRecord, IntakeStatus, sha256_file,
)


def test_new_chapters_wait_for_permission_and_are_counted(tmp_path):
    manifest = BookIntakeManifest(tmp_path / "intake.db")
    manifest.add_book(BookRecord("B1", "Example", "A. Author", "1st"))
    manifest.add_chapter("B1", "Chapter 1", "chapter-1.pdf")
    coverage = manifest.coverage("B1")
    assert coverage["awaiting_permission"] == 1
    assert coverage["total"] == 1


def test_extraction_states_require_explicit_permission(tmp_path):
    manifest = BookIntakeManifest(tmp_path / "intake.db")
    manifest.add_book(BookRecord("B1", "Example", "A. Author", "1st"))
    manifest.add_chapter("B1", "Chapter 1", "chapter-1.pdf")
    with pytest.raises(ValueError, match="permission decision"):
        manifest.set_status("B1", "Chapter 1", IntakeStatus.PROCESSING)


def test_open_license_requires_details(tmp_path):
    manifest = BookIntakeManifest(tmp_path / "intake.db")
    manifest.add_book(BookRecord("B1", "Example", "A. Author", "1st"))
    manifest.add_chapter("B1", "Chapter 1", "chapter-1.pdf")
    with pytest.raises(ValueError, match="requires details"):
        manifest.set_status("B1", "Chapter 1", IntakeStatus.AUTHORISED, "open_license")


def test_permissioned_chapter_can_be_processed_and_reviewed(tmp_path):
    manifest = BookIntakeManifest(tmp_path / "intake.db")
    manifest.add_book(BookRecord("B1", "Example", "A. Author", "1st"))
    manifest.add_chapter("B1", "Chapter 1", "chapter-1.pdf")
    manifest.set_status("B1", "Chapter 1", IntakeStatus.AUTHORISED, "user_authored")
    manifest.set_status("B1", "Chapter 1", IntakeStatus.PROCESSING)
    manifest.set_status("B1", "Chapter 1", IntakeStatus.PROCESSED)
    manifest.set_status("B1", "Chapter 1", IntakeStatus.REVIEWED)
    assert manifest.coverage("B1")["reviewed"] == 1


def test_rejected_chapter_cannot_be_reactivated(tmp_path):
    manifest = BookIntakeManifest(tmp_path / "intake.db")
    manifest.add_book(BookRecord("B1", "Example", "A. Author", "1st"))
    manifest.add_chapter("B1", "Chapter 1", "chapter-1.pdf")
    manifest.set_status("B1", "Chapter 1", IntakeStatus.REJECTED)
    with pytest.raises(ValueError, match="Rejected"):
        manifest.set_status("B1", "Chapter 1", IntakeStatus.AUTHORISED, "user_authored")


def test_checksum_and_duplicate_detection(tmp_path):
    source = tmp_path / "book.txt"
    source.write_text("test source")
    digest = hashlib.sha256(b"test source").hexdigest()
    assert sha256_file(source) == digest
    manifest = BookIntakeManifest(tmp_path / "intake.db")
    manifest.add_book(BookRecord("B1", "Example", "A. Author", "1st"))
    assert manifest.add_chapter("B1", "Chapter 1", source.name, digest)
    assert not manifest.add_chapter("B1", "Chapter 1", source.name, digest)
    assert manifest.chapters("B1")[0].checksum_sha256 == digest
    with pytest.raises(ValueError, match="SHA-256"):
        manifest.add_chapter("B1", "Chapter 2", "bad.pdf", "not-a-hash")
