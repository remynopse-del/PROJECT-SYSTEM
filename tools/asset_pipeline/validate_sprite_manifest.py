#!/usr/bin/env python3
"""Validate a PROJECT-SYSTEM sprite atlas manifest (standard library only).

Usage:
  python tools/asset_pipeline/validate_sprite_manifest.py path/to/manifest.json

Manifest paths are resolved relative to the manifest file. The atlas must be PNG.
"""
from __future__ import annotations

import json
import struct
import sys
from pathlib import Path
from typing import Any


def fail(message: str) -> None:
    raise ValueError(message)


def png_size(path: Path) -> tuple[int, int]:
    with path.open("rb") as stream:
        header = stream.read(24)
    if len(header) < 24 or header[:8] != b"\x89PNG\r\n\x1a\n" or header[12:16] != b"IHDR":
        fail(f"Atlas is not a valid PNG with an IHDR header: {path}")
    return struct.unpack(">II", header[16:24])


def validate(manifest_path: Path) -> list[str]:
    data: dict[str, Any] = json.loads(manifest_path.read_text(encoding="utf-8"))
    errors: list[str] = []
    if data.get("schema_version") != 1:
        fail("schema_version must be 1")

    atlas = data.get("atlas")
    if not isinstance(atlas, dict) or not isinstance(atlas.get("image"), str):
        fail("atlas.image must be a relative PNG path")
    image_path = (manifest_path.parent / atlas["image"]).resolve()
    if not image_path.is_file():
        fail(f"Atlas image does not exist: {image_path}")
    actual_width, actual_height = png_size(image_path)
    declared = (atlas.get("width"), atlas.get("height"))
    if declared != (actual_width, actual_height):
        errors.append(
            f"atlas dimensions declare {declared[0]}x{declared[1]}, "
            f"but PNG is {actual_width}x{actual_height}"
        )
    if atlas.get("filter", "nearest") != "nearest":
        errors.append("pixel-art atlas.filter must be 'nearest' to prevent blur")

    animations = data.get("animations")
    if not isinstance(animations, dict) or not animations:
        fail("animations must be a non-empty object")

    occupied: list[tuple[str, int, int, int, int]] = []
    frame_count = 0
    for animation_name, animation in animations.items():
        if not isinstance(animation, dict):
            errors.append(f"{animation_name}: animation entry must be an object")
            continue
        fps = animation.get("fps", 8)
        if not isinstance(fps, (int, float)) or fps <= 0 or fps > 60:
            errors.append(f"{animation_name}: fps must be between 0 and 60")
        frames = animation.get("frames")
        if not isinstance(frames, list) or not frames:
            errors.append(f"{animation_name}: frames must be a non-empty array")
            continue

        expected_size = None
        expected_pivot = None
        for index, frame in enumerate(frames):
            label = f"{animation_name}[{index}]"
            if not isinstance(frame, dict):
                errors.append(f"{label}: frame must be an object")
                continue
            rect = tuple(frame.get(key) for key in ("x", "y", "w", "h"))
            if any(not isinstance(value, int) for value in rect):
                errors.append(f"{label}: x, y, w and h must be integers")
                continue
            x, y, width, height = rect
            if x < 0 or y < 0 or width <= 0 or height <= 0:
                errors.append(f"{label}: frame rectangle must have positive size and non-negative origin")
                continue
            if x + width > actual_width or y + height > actual_height:
                errors.append(f"{label}: frame rectangle extends outside the atlas")
            size = (width, height)
            if expected_size is None:
                expected_size = size
            elif size != expected_size:
                errors.append(f"{label}: frame size {size} differs from {expected_size}; keep a stable canvas")
            pivot = frame.get("pivot", [width // 2, height - 1])
            if (not isinstance(pivot, list) or len(pivot) != 2
                    or any(not isinstance(v, (int, float)) for v in pivot)):
                errors.append(f"{label}: pivot must be [x, y]")
            elif expected_pivot is None:
                expected_pivot = pivot
            elif pivot != expected_pivot:
                errors.append(f"{label}: pivot {pivot} differs from {expected_pivot}; check foot/root alignment")
            duration = frame.get("duration_ms")
            if duration is not None and (not isinstance(duration, int) or duration < 1 or duration > 5000):
                errors.append(f"{label}: duration_ms must be an integer from 1 to 5000")
            for other_name, ox, oy, ow, oh in occupied:
                overlaps = x < ox + ow and x + width > ox and y < oy + oh and y + height > oy
                if overlaps:
                    errors.append(f"{label}: rectangle overlaps {other_name}; add atlas padding")
            occupied.append((label, x, y, width, height))
            frame_count += 1

    print(f"Validated {len(animations)} animations and {frame_count} frames.")
    return errors


def main() -> int:
    if len(sys.argv) != 2:
        print(__doc__.strip(), file=sys.stderr)
        return 2
    path = Path(sys.argv[1]).resolve()
    try:
        errors = validate(path)
    except (OSError, json.JSONDecodeError, ValueError) as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 1
    if errors:
        for error in errors:
            print(f"ERROR: {error}", file=sys.stderr)
        return 1
    print("Sprite manifest passed.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
