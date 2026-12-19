"""Command-line entry point for PROJECT-SYSTEM."""
import argparse
import json
from pathlib import Path
from .models import Claim, Classification
from .sources import Source
from .store import KnowledgeStore
from .providers import PROVIDERS
from .review import inspect_claim
from .simulation import WorldSimulation, SimulationError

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
    sim_init = commands.add_parser("sim-init", help="Create a local fictional world save")
    sim_init.add_argument("--world-id", required=True)
    sim_init.add_argument("--seed", type=int, required=True)
    sim_init.add_argument("--save", type=Path, required=True)
    sim_entity = commands.add_parser("sim-add-entity", help="Add an entity to a world save")
    sim_entity.add_argument("--save", type=Path, required=True)
    sim_entity.add_argument("--entity-id", required=True)
    sim_entity.add_argument("--attributes", default="{}", help="JSON object of integer attributes")
    sim_act = commands.add_parser("sim-act", help="Perform a supported world action")
    sim_act.add_argument("--save", type=Path, required=True)
    sim_act.add_argument("--entity-id", required=True)
    sim_act.add_argument("--action", choices=["skill_check", "adjust_attribute"], required=True)
    sim_act.add_argument("--difficulty", type=int)
    sim_act.add_argument("--attribute")
    sim_act.add_argument("--delta", type=int)
    sim_status = commands.add_parser("sim-status", help="Show world state and event count")
    sim_status.add_argument("--save", type=Path, required=True)
    args = parser.parse_args()

    store = None if args.command.startswith("sim-") else KnowledgeStore(args.db)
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
    elif args.command == "sim-init":
        world = WorldSimulation.create(args.world_id, args.seed)
        world.save(args.save)
        print(json.dumps({"world_id": args.world_id, "seed": args.seed, "save": str(args.save)}))
    elif args.command == "sim-add-entity":
        world = WorldSimulation.load(args.save)
        try:
            attributes = json.loads(args.attributes)
            if not isinstance(attributes, dict):
                raise ValueError("Attributes must be a JSON object")
            event = world.add_entity(args.entity_id, attributes)
        except (ValueError, SimulationError) as exc:
            parser.error(str(exc))
        world.save(args.save)
        print(json.dumps(event.to_dict(), indent=2))
    elif args.command == "sim-act":
        world = WorldSimulation.load(args.save)
        try:
            parameters = {}
            if args.action == "skill_check":
                if args.difficulty is None:
                    raise ValueError("--difficulty is required for skill_check")
                parameters["difficulty"] = args.difficulty
            else:
                if args.attribute is None or args.delta is None:
                    raise ValueError("--attribute and --delta are required for adjust_attribute")
                parameters.update(attribute=args.attribute, delta=args.delta)
            event = world.act(args.entity_id, args.action, **parameters)
        except (ValueError, SimulationError) as exc:
            parser.error(str(exc))
        world.save(args.save)
        print(json.dumps(event.to_dict(), indent=2))
    elif args.command == "sim-status":
        world = WorldSimulation.load(args.save)
        print(json.dumps({"state": world.state.to_dict(), "event_count": len(world.events)}, indent=2))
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
