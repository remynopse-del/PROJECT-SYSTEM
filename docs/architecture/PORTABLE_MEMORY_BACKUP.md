# Portable memory backup and recovery

PROJECT-SYSTEM's local SQLite knowledge store is the current durable research memory. This module adds a portable ZIP backup containing a consistent SQLite snapshot and a manifest with a SHA-256 digest.

## Python API

    from project_system.memory_backup import create_backup, verify_backup, restore_backup
    create_backup('.project-system/knowledge.db', 'backups/knowledge-2026-12-20.zip')
    print(verify_backup('backups/knowledge-2026-12-20.zip'))
    restore_backup('backups/knowledge-2026-12-20.zip', 'recovered/knowledge.db')

Restoring over an existing database requires explicit `overwrite=True`. The restore validates archive structure, digest and SQLite integrity before atomically replacing the destination.

## Operational cautions

- Backups are not encrypted. Store them privately and protect the device/account.
- A backup is a snapshot, not a synchronisation protocol.
- Do not restore over a database currently used by a running application.
- Keep a separate copy; a backup stored only beside the original does not protect against device loss.
- The manifest proves byte integrity, not correctness, provenance or truth of stored claims.
- Exported data may contain sensitive notes or source metadata. Do not publish a backup archive in the public repository.

## Recovery test

The test suite creates a temporary database, exports it, verifies the archive, restores it to a separate path, and checks that the original record survives. It also checks tamper detection, unexpected archive members and overwrite protection.