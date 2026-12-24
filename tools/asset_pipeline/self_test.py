#!/usr/bin/env python3
"""Small offline regression suite for validate_sprite_manifest.py."""
from __future__ import annotations

import importlib.util
import json
import struct
import tempfile
import zlib
from pathlib import Path

MODULE = Path(__file__).with_name("validate_sprite_manifest.py")
SPEC = importlib.util.spec_from_file_location("sprite_manifest_validator", MODULE)
assert SPEC and SPEC.loader
VALIDATOR = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(VALIDATOR)


def png_chunk(kind: bytes, payload: bytes) -> bytes:
    return struct.pack(">I", len(payload)) + kind + payload + struct.pack(">I", zlib.crc32(kind + payload) & 0xFFFFFFFF)


def write_png(path: Path, width: int, height: int) -> None:
    rows = b"".join(b"\x00" + b"\x00\x00\x00\xff" * width for _ in range(height))
    path.write_bytes(
        b"\x89PNG\r\n\x1a\n"
        + png_chunk(b"IHDR", struct.pack(">IIBBBBB", width, height, 8, 6, 0, 0, 0))
        + png_chunk(b"IDAT", zlib.compress(rows))
        + png_chunk(b"IEND", b"")
    )


def manifest() -> dict:
    return {
        "schema_version": 1,
        "atlas": {"image": "atlas.png", "width": 64, "height": 32, "filter": "nearest"},
        "animations": {
            "idle": {
                "fps": 6,
                "loop": True,
                "frames": [
                    {"x": 0, "y": 0, "w": 32, "h": 32, "pivot": [16, 29]},
                    {"x": 32, "y": 0, "w": 32, "h": 32, "pivot": [16, 29]},
                ],
            }
        },
    }


def run() -> None:
    with tempfile.TemporaryDirectory() as temp:
        root = Path(temp)
        write_png(root / "atlas.png", 64, 32)
        path = root / "manifest.json"
        data = manifest()
        path.write_text(json.dumps(data), encoding="utf-8")
        assert VALIDATOR.validate(path) == [], "valid manifest should pass"

        bad = manifest()
        bad["animations"]["idle"]["frames"][1]["x"] = 16
        path.write_text(json.dumps(bad), encoding="utf-8")
        assert any("overlaps" in error for error in VALIDATOR.validate(path)), "overlap should fail"

        bad = manifest()
        bad["animations"]["idle"]["frames"][1]["pivot"] = [15, 29]
        path.write_text(json.dumps(bad), encoding="utf-8")
        assert any("pivot" in error for error in VALIDATOR.validate(path)), "pivot drift should fail"

        bad = manifest()
        bad["animations"]["idle"]["frames"][1]["x"] = 48
        path.write_text(json.dumps(bad), encoding="utf-8")
        assert any("outside" in error for error in VALIDATOR.validate(path)), "out-of-bounds frame should fail"

    print("Asset pipeline self-tests passed (valid, overlap, pivot drift, out-of-bounds).")


if __name__ == "__main__":
    run()
