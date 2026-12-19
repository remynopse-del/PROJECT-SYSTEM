"""Command-line entry point for PROJECT-SYSTEM."""
import argparse
import json
from pathlib import Path
from .models import Claim, Classification
from .sources import Source
from .store import KnowledgeStore
from .providers import PROVIDERS
from .review import inspect_claim

DEFAULT_DB = Path(".project-system/knowledge.db")

def main() -> None:
    parser = argparse.ArgumentParser(prog="project-system")
    parser.add_argument("--db", type=Path, default=DEFAULT_DB, help="SQLite database path")
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("init", help="Create the local knowledge database")
    add = commands.add_parser("add-claim", help="Add an evidence-aware claim")
    add.add_argument("--text", required=True)
    add.add_argument("--classification", choices=[x.value for x in Classification], default=Classification.UNKNOWN.value)
    add.add_argument("--confidence", type=float)
    add.add_argument("--rationale", default="")
    commands.add_parser("list-claims", help="List stored claims")
    search_claims = commands.add_parser("search-claims", help="Search claim text with SQLite FTS")
    search_claims.add_argument("--query", required=True)
    search_claims.add_argument("--limit", type=int, default=20)
    source = commands.add_parser("add-source", help="Register source metadata only")
    source.add_argument("--title", required=True)
    source.add_argument("--url")
    source.add_argument("--publisher", default="")
    source.add_argument("--published-at")
    source.add_argument("--access-notes", default="")
    source.add_argument("--origin-id", default="", help="Shared identifier for the original report/evidence chain")
    commands.add_parser("list-sources", help="List registered sources")
    review = commands.add_parser("review-claim", help="Review linked evidence for a claim")
    review.add_argument("--claim-id", required=True)
    catalog = commands.add_parser("search-catalog", help="Search permitted scholarly metadata APIs")
    catalog.add_argument("--provider", choices=sorted(PROVIDERS), required=True)
    catalog.add_argument("--query", required=True)
    catalog.add_argument("--limit", type=int, default=10)
    catalog.add_argument("--register", action="store_true", help="Save returned metadata locally")
    args = parser.parse_args()

    store = KnowledgeStore(args.db)
    if args.command == "init":
        print(f"Initialised {args.db}")
    elif args.command == "add-claim":
        claim = Claim(args.text, Classification(args.classification), confidence=args.confidence, rationale=args.rationale)
        store.add_claim(claim)
        print(f"Added claim {claim.claim_id}")
    elif args.command == "list-claims":
        print(json.dumps(store.list_claims(), indent=2))
    elif args.command == "search-claims":
        print(json.dumps(store.search_claims(args.query, args.limit), indent=2))
    elif args.command == "add-source":
        item = Source(title=args.title, url=args.url, publisher=args.publisher,
                      published_at=args.published_at, access_notes=args.access_notes,
                      origin_id=args.origin_id)
        print("Registered" if store.add_source(item) else "Already registered", item.source_id)
    elif args.command == "list-sources":
        print(json.dumps(store.list_sources(), indent=2))
    elif args.command == "review-claim":
        claim = next((c for c in store.list_claims() if c["claim_id"] == args.claim_id), None)
        if claim is None:
            parser.error(f"Unknown claim ID: {args.claim_id}")
        evidence = store.evidence_summary_for_claim(args.claim_id)
        claim_model = Claim(text=claim["text"], classification=Classification(claim["classification"]),
                            confidence=claim["confidence"], rationale=claim["rationale"],
                            claim_id=claim["claim_id"], created_at=claim["created_at"])
        findings = inspect_claim(claim_model,
            supporting_sources=evidence["independent_support_count"],
            contradicting_sources=evidence["contradicting_source_count"])
        output_findings = [{"code": f.code, "severity": f.severity, "message": f.message} for f in findings]
        print(json.dumps({**evidence, "findings": output_findings}, indent=2))
    elif args.command == "search-catalog":
        results = PROVIDERS[args.provider]().search(args.query, args.limit)
        output = []
        for result in results:
            record = {"title": result.title, "url": result.url, "publisher": result.publisher,
                      "published_at": result.published_at, "provider": result.provider,
                      "external_id": result.external_id}
            if args.register:
                item = Source(title=result.title, url=result.url, publisher=result.publisher,
                              published_at=result.published_at, provider=result.provider,
                              external_id=result.external_id,
                              access_notes="Bibliographic metadata only; full text not retrieved.")
                record["registered"] = store.add_source(item)
                record["source_id"] = item.source_id
            output.append(record)
        print(json.dumps(output, indent=2))

if __name__ == "__main__":
    main()
