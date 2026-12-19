#!/usr/bin/env python3
"""Index EPUB chapter structure without exporting or storing book text.

The output is metadata only: source hash, edition metadata, spine locators,
chapter labels/titles, and document lengths. Do not commit extracted book text.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import posixpath
import re
import zipfile
import xml.etree.ElementTree as ET
from html.parser import HTMLParser
from pathlib import PurePosixPath
from urllib.parse import unquote, urlsplit

CHAPTER_RE = re.compile(r"^\s*chapter\s+(\d{1,4})\s*[:.\-–—]?\s*(.*?)\s*$", re.I)


def local_name(tag: str) -> str:
    return tag.rsplit("}", 1)[-1].lower()


def child_text(root: ET.Element, wanted: str) -> str | None:
    for node in root.iter():
        if local_name(node.tag) == wanted.lower() and node.text:
            value = " ".join(node.text.split())
            if value:
                return value
    return None


class TextProbe(HTMLParser):
    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.parts: list[str] = []
        self.headings: list[str] = []
        self._heading_depth = 0
        self._heading_parts: list[str] = []
        self._in_document_title = False
        self.document_title_parts: list[str] = []

    @property
    def document_title(self) -> str:
        return " ".join(" ".join(self.document_title_parts).split())

    def handle_starttag(self, tag: str, attrs) -> None:
        if tag.lower() == "title":
            self._in_document_title = True
        if tag.lower() in {"h1", "h2", "h3"}:
            self._heading_depth += 1
            self._heading_parts = []

    def handle_endtag(self, tag: str) -> None:
        if tag.lower() == "title":
            self._in_document_title = False
        if tag.lower() in {"h1", "h2", "h3"} and self._heading_depth:
            heading = " ".join(" ".join(self._heading_parts).split())
            if heading:
                self.headings.append(heading)
            self._heading_depth -= 1
            self._heading_parts = []

    def handle_data(self, data: str) -> None:
        value = " ".join(data.split())
        if value:
            self.parts.append(value)
            if self._in_document_title:
                self.document_title_parts.append(value)
            if self._heading_depth:
                self._heading_parts.append(value)


def safe_member(base: str, href: str) -> str:
    """Resolve an EPUB href without allowing absolute or traversal paths."""
    decoded = unquote(href)
    parsed = urlsplit(decoded)
    if parsed.scheme or parsed.netloc or parsed.path.startswith("/") or "\\" in parsed.path:
        raise ValueError(f"Unsafe EPUB member path: {href}")
    if any(part == ".." for part in PurePosixPath(parsed.path).parts):
        raise ValueError(f"EPUB member escapes package directory: {href}")
    joined = posixpath.normpath(posixpath.join(base, parsed.path))
    if joined in {"", ".", ".."} or joined.startswith("../"):
        raise ValueError(f"EPUB member escapes package directory: {href}")
    return joined


def clean_chapter_title(value: str) -> str | None:
    title = " ".join(value.split()).strip()
    title = re.sub(r"\s+\d{1,4}$", "", title).strip()
    words = title.split()
    if len(words) > 1 and len(words) % 2 == 0:
        midpoint = len(words) // 2
        if " ".join(words[:midpoint]).casefold() == " ".join(words[midpoint:]).casefold():
            title = " ".join(words[:midpoint])
    return title or None


def index_epub(path: str) -> dict:
    digest = hashlib.sha256()
    with open(path, "rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(block)

    with zipfile.ZipFile(path) as archive:
        bad_member = archive.testzip()
        if bad_member:
            raise ValueError(f"Corrupt EPUB member: {bad_member}")

        container = ET.fromstring(archive.read("META-INF/container.xml"))
        rootfile = next((n for n in container.iter() if local_name(n.tag) == "rootfile"), None)
        if rootfile is None or not rootfile.attrib.get("full-path"):
            raise ValueError("EPUB container has no OPF rootfile")

        opf_path = rootfile.attrib["full-path"]
        package = ET.fromstring(archive.read(opf_path))
        base = str(PurePosixPath(opf_path).parent)
        if base == ".":
            base = ""

        manifest = {}
        for node in package.iter():
            if local_name(node.tag) == "item" and node.attrib.get("id"):
                manifest[node.attrib["id"]] = node.attrib

        spine = [
            node.attrib.get("idref")
            for node in package.iter()
            if local_name(node.tag) == "itemref" and node.attrib.get("idref")
        ]
        if not spine:
            raise ValueError("EPUB OPF has no readable spine")

        chapters: dict[int, dict] = {}
        unclassified = 0
        for position, item_id in enumerate(spine):
            item = manifest.get(item_id)
            if not item or not item.get("href"):
                continue
            member = safe_member(base, item["href"])
            media = item.get("media-type", "")
            if media not in {"application/xhtml+xml", "text/html"} and not member.lower().endswith((".xhtml", ".html", ".htm")):
                continue
            try:
                probe = TextProbe()
                probe.feed(archive.read(member).decode("utf-8", "replace"))
            except KeyError:
                continue

            text = " ".join(probe.parts)
            metadata_match = CHAPTER_RE.match(probe.document_title)
            heading_match = next((CHAPTER_RE.match(h) for h in probe.headings if CHAPTER_RE.match(h)), None)

            # Many EPUBs put the chapter number in the XHTML <title> metadata
            # and the human-readable chapter name in a separate h1 element.
            # Never infer a chapter label from the opening body text.
            match = metadata_match or heading_match
            if not match:
                unclassified += 1
                continue

            number = int(match.group(1))
            heading_title = next(
                (h for h in probe.headings if h and not CHAPTER_RE.match(h)),
                None,
            )
            title_value = heading_title if metadata_match and heading_title else match.group(2)
            title = clean_chapter_title(title_value)
            record = {
                "number": number,
                "title": title,
                "spine_position": position,
                "href": member,
                "text_characters": len(text),
            }
            previous = chapters.get(number)
            if previous is None or record["text_characters"] > previous["text_characters"]:
                chapters[number] = record

        return {
            "source_filename": os.path.basename(path),
            "sha256": digest.hexdigest(),
            "file_bytes": os.path.getsize(path),
            "title": child_text(package, "title"),
            "creator": child_text(package, "creator"),
            "spine_document_count": len(spine),
            "numbered_chapter_count": len(chapters),
            "chapters": [chapters[n] for n in sorted(chapters)],
            "unclassified_spine_documents": unclassified,
            "contains_full_text": False,
        }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("epub", help="Path to a local EPUB file")
    parser.add_argument("--output", "-o", help="Write JSON metadata to this path; stdout otherwise")
    args = parser.parse_args()
    rendered = json.dumps(index_epub(args.epub), ensure_ascii=False, indent=2) + "\n"
    if args.output:
        with open(args.output, "w", encoding="utf-8") as stream:
            stream.write(rendered)
    else:
        print(rendered, end="")


if __name__ == "__main__":
    main()
