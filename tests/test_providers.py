import json
import pytest
from project_system.providers import CrossrefProvider, OpenAlexProvider, ArxivProvider


def test_crossref_metadata_is_normalised():
    payload = {"message": {"items": [{
        "title": ["A research title"], "URL": "https://doi.org/10.1/example",
        "publisher": "Example Press", "DOI": "10.1/example",
        "published-print": {"date-parts": [[2024, 3, 2]]}
    }]}}
    provider = CrossrefProvider(lambda url: json.dumps(payload).encode())
    item = provider.search("research")[0]
    assert item.title == "A research title"
    assert item.published_at == "2024-03-02"
    assert item.provider == "crossref"


def test_openalex_metadata_is_normalised():
    payload = {"results": [{
        "title": "A paper", "id": "https://openalex.org/W1",
        "publication_date": "2023-01-02", "doi": "https://doi.org/10.x",
        "primary_location": {"landing_page_url": "https://example.org/paper",
                             "source": {"display_name": "Journal"}}
    }]}
    item = OpenAlexProvider(lambda url: json.dumps(payload).encode()).search("paper")[0]
    assert item.publisher == "Journal"
    assert item.url == "https://example.org/paper"


def test_arxiv_atom_metadata_is_normalised():
    xml = b'''<feed xmlns="http://www.w3.org/2005/Atom">
      <entry><id>https://arxiv.org/abs/1234.5678</id>
      <title> An arXiv paper </title><published>2024-04-05T00:00:00Z</published></entry>
    </feed>'''
    item = ArxivProvider(lambda url: xml).search("agents")[0]
    assert item.title == "An arXiv paper"
    assert item.published_at == "2024-04-05"


@pytest.mark.parametrize("query,limit", [("", 10), ("x", 0), ("x", 51)])
def test_provider_input_validation(query, limit):
    with pytest.raises(ValueError):
        CrossrefProvider(lambda url: b"{}").search(query, limit)
