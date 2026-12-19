"""Command-line entry point for PROJECT-SYSTEM."""
import argparse
import json
from pathlib import Path
from .models import Claim, Classification
from .sources import Source
from .store import KnowledgeStore

DEFAULT_DB = Path(".project-system/knowledge.db")


def main() -> None:
    parser = argparse.ArgumentParser(prog="project-system")
    parser.add_argument("--db", type=Path, default=DEFAULT_DB,
                        help="SQLite database path")
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("init", help="Create the local knowledge database")
    add = commands.add_parser("add-claim", help="Add an evidence-aware claim")
    add.add_argument("--text", required=True)
    add.add_argument("--classification", choices=[x.value for x in Classification],
                     default=Classification.UNKNOWN.value)
    add.add_argument("--confidence", type=float)
    add.add_argument("--rationale", default="")
    commands.add_parser("list-claims", help="List stored claims")
    source = commands.add_parser("add-source", help="Register a source; does not download its content")
    source.add_argument("--title", required=True)
    source.add_argument("--url")
    source.add_argument("--publisher", default="")
    source.add_argument("--published-at")
    source.add_argument("--access-notes", default="")
    commands.add_parser("list-sources", help="List registered sources")
    args = parser.parse_args()

    store = KnowledgeStore(args.db)
    if args.command == "init":
        print(f"Initialised {args.db}")
    elif args.command == "add-claim":
        claim = Claim(args.text, Classification(args.classification),
                      confidence=args.confidence, rationale=args.rationale)
        store.add_claim(claim)
        print(f"Added claim {claim.claim_id}")
    elif args.command == "list-claims":
        print(json.dumps(store.list_claims(), indent=2))
    elif args.command == "add-source":
        item = Source(title=args.title, url=args.url, publisher=args.publisher,
                      published_at=args.published_at, access_notes=args.access_notes)
        store.add_source(item)
        print(f"Registered source {item.source_id}")
    elif args.command == "list-sources":
        print(json.dumps(store.list_sources(), indent=2))


if __name__ == "__main__":
    main()
