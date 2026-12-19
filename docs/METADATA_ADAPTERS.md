# Scholarly metadata adapters

PROJECT-SYSTEM currently supports metadata search against:

- Crossref works API
- OpenAlex works API
- arXiv Atom API

Example:

```bash
project-system search-catalog --provider openalex --query "continual learning agents" --limit 10
project-system search-catalog --provider crossref --query "retrieval augmented generation" --limit 10 --register
project-system search-catalog --provider arxiv --query "large language model agents" --limit 10
```

These adapters retrieve bibliographic metadata only. They do not download article PDFs or bypass paywalls. Registering results records title, URL, publisher, publication date, provider and external identifier in the local database. Check each provider's current API terms and rate limits before large-scale use. Add a contact email or provider-specific polite-pool configuration before production-scale requests.
