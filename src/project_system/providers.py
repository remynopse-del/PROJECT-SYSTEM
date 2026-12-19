"""Metadata-only scholarly catalogue adapters.

These adapters request bibliographic metadata, not full-text articles. Respect
provider rate limits and terms; users remain responsible for permitted use.
"""
from dataclasses import dataclass
from typing import Callable
from urllib.parse import urlencode
from urllib.request import Request, urlopen
from xml.etree import ElementTree


@dataclass(frozen=True, slots=True)
class SearchResult:
    title: str
    url: str | None
    publisher: str = ""
    published_at: str | None = None
    provider: str = ""
    external_id: str = ""


Transport = Callable[[str], bytes]


def _get(url: str) -> bytes:
    request = Request(url, headers={"User-Agent": "PROJECT-SYSTEM/0.1 (metadata research)"})
    with urlopen(request, timeout=20) as response:
        return response.read()


def _first(value):
    if isinstance(value, list):
        return value[0] if value else ""
    return value or ""


class CrossrefProvider:
    name = "crossref"

    def __init__(self, transport: Transport = _get):
        self.transport = transport

    def search(self, query: str, limit: int = 10) -> list[SearchResult]:
        if not query.strip():
            raise ValueError("Search query cannot be empty")
        if not 1 <= limit <= 50:
            raise ValueError("Limit must be between 1 and 50")
        params = urlencode({"query.bibliographic": query, "rows": limit})
        payload = self.transport("https://api.crossref.org/works?" + params)
        import json
        items = json.loads(payload).get("message", {}).get("items", [])
        results = []
        for item in items:
            title = _first(item.get("title"))
            if not title:
                continue
            date_parts = (item.get("published-print") or item.get("published-online") or {}).get("date-parts", [])
            date = "-".join(str(x).zfill(2) for x in date_parts[0]) if date_parts else None
            results.append(SearchResult(
                title=title, url=item.get("URL"), publisher=item.get("publisher", ""),
                published_at=date, provider=self.name, external_id=item.get("DOI", "")
            ))
        return results


class OpenAlexProvider:
    name = "openalex"

    def __init__(self, transport: Transport = _get):
        self.transport = transport

    def search(self, query: str, limit: int = 10) -> list[SearchResult]:
        if not query.strip():
            raise ValueError("Search query cannot be empty")
        if not 1 <= limit <= 50:
            raise ValueError("Limit must be between 1 and 50")
        params = urlencode({"search": query, "per-page": limit})
        payload = self.transport("https://api.openalex.org/works?" + params)
        import json
        items = json.loads(payload).get("results", [])
        results = []
        for item in items:
            title = item.get("title")
            if not title:
                continue
            location = item.get("primary_location") or {}
            source = location.get("source") or {}
            landing = location.get("landing_page_url") or item.get("doi")
            results.append(SearchResult(
                title=title, url=landing, publisher=source.get("display_name", "OpenAlex"),
                published_at=item.get("publication_date"), provider=self.name,
                external_id=item.get("id", "")
            ))
        return results


class ArxivProvider:
    name = "arxiv"
    NS = {"a": "http://www.w3.org/2005/Atom"}

    def __init__(self, transport: Transport = _get):
        self.transport = transport

    def search(self, query: str, limit: int = 10) -> list[SearchResult]:
        if not query.strip():
            raise ValueError("Search query cannot be empty")
        if not 1 <= limit <= 50:
            raise ValueError("Limit must be between 1 and 50")
        params = urlencode({"search_query": f"all:{query}", "start": 0, "max_results": limit})
        root = ElementTree.fromstring(self.transport("https://export.arxiv.org/api/query?" + params))
        results = []
        for entry in root.findall("a:entry", self.NS):
            title = " ".join((entry.findtext("a:title", default="", namespaces=self.NS)).split())
            if not title:
                continue
            results.append(SearchResult(
                title=title,
                url=entry.findtext("a:id", default="", namespaces=self.NS) or None,
                publisher="arXiv",
                published_at=entry.findtext("a:published", default="", namespaces=self.NS)[:10] or None,
                provider=self.name,
                external_id=entry.findtext("a:id", default="", namespaces=self.NS)
            ))
        return results


PROVIDERS = {
    "crossref": CrossrefProvider,
    "openalex": OpenAlexProvider,
    "arxiv": ArxivProvider,
}
