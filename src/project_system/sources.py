"""Source metadata records. This module stores provenance, not copyrighted content."""
from dataclasses import dataclass
from datetime import datetime, timezone
from hashlib import sha256
from urllib.parse import urlparse

@dataclass(frozen=True, slots=True)
class Source:
    title: str
    url: str | None = None
    publisher: str = ""
    published_at: str | None = None
    access_notes: str = ""
    source_id: str = ""
    accessed_at: str = ""
    provider: str = ""
    external_id: str = ""
    origin_id: str = ""

    def __post_init__(self) -> None:
        title = self.title.strip()
        if not title:
            raise ValueError("Source title cannot be empty")
        object.__setattr__(self, "title", title)
        if self.url:
            parsed = urlparse(self.url)
            if parsed.scheme not in {"http", "https"} or not parsed.netloc:
                raise ValueError("Source URL must be an absolute HTTP(S) URL")
        if not self.source_id:
            identity = self.url or (f"{self.provider}|{self.external_id}" if self.provider or self.external_id else f"{title}|{self.publisher}")
            object.__setattr__(self, "source_id", sha256(identity.encode()).hexdigest()[:24])
        if not self.accessed_at:
            object.__setattr__(self, "accessed_at", datetime.now(timezone.utc).isoformat())
