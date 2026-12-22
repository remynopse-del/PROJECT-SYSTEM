"""Command-line entry point for PROJECT-SYSTEM."""
import argparse
import json
import os
from pathlib import Path
from .models import Claim, Classification
from .sources import Source
from .store import KnowledgeStore
from .providers import PROVIDERS
from .review import inspect_claim
from .projection import reviewed_projection
from .sync import sync_reviewed_knowledge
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
    link = commands.add_parser("link-source", help="Link a source to a claim with provenance relationship and locator")
    link.add_argument("--claim-id", required=True)
    link.add_argument("--source-id", required=True)
    link.add_argument("--relationship", choices=["supports", "contradicts", "context"], required=True)
    link.add_argument("--locator", default="")
    review = commands.add_parser("review-claim", help="Review linked evidence for a claim")
    review.add_argument("--claim-id", required=True)
    source_review = commands.add_parser("review-source-link", help="Record a human inspection of one linked source locator")
    source_review.add_argument("--claim-id", required=True)
    source_review.add_argument("--source-id", required=True)
    source_review.add_argument("--relationship", choices=["supports", "contradicts", "context"], required=True)
    source_review.add_argument("--assessment", choices=["supports", "contradicts", "context", "insufficient"], required=True)
    source_review.add_argument("--rationale", required=True)
    source_review.add_argument("--reviewer", required=True)
    set_review = commands.add_parser("set-claim-review", help="Record human approval status for mobile retrieval")
    set_review.add_argument("--claim-id", required=True)
    set_review.add_argument("--status", choices=["pending", "approved", "rejected"], required=True)
    set_review.add_argument("--reviewer", required=True)
    commands.add_parser("export-reviewed", help="Export approved claim metadata and source provenance as JSON")
    sync_reviewed = commands.add_parser("sync-reviewed", help="Sync the approved snapshot to the secure Scofox control plane")
    sync_reviewed.add_argument("--endpoint", default=os.environ.get("SCOFOX_CONTROL_URL"))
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
    sim_act.add_argument("--action", choices=["skill_check", "adjust_attribute", "grant_xp", "unlock_skill", "inventory_change", "quest_transition", "combat_attack"], required=True)
    sim_act.add_argument("--difficulty", type=int)
    sim_act.add_argument("--attribute")
    sim_act.add_argument("--delta", type=int)
    sim_act.add_argument("--amount", type=int)
    sim_act.add_argument("--skill-id")
    sim_act.add_argument("--required-level", type=int, default=1)
    sim_act.add_argument("--cost-xp", type=int, default=0)
    sim_act.add_argument("--item-id")
    sim_act.add_argument("--max-stack", type=int, default=99)
    sim_act.add_argument("--quest-id")
    sim_act.add_argument("--status")
    sim_act.add_argument("--target-id")
    sim_act.add_argument("--power", type=int, default=1)
    sim_act.add_argument("--defense", type=int, default=10)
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
    elif args.command == "link-source":
        try:
            store.link_source(args.claim_id, args.source_id, args.relationship, args.locator)
        except ValueError as exc:
            parser.error(str(exc))
        print(f"Linked {args.source_id} to {args.claim_id} as {args.relationship}")
    elif args.command == "review-source-link":
        try:
            store.review_source_link(
                args.claim_id, args.source_id, args.relationship,
                args.assessment, args.rationale, args.reviewer,
            )
        except ValueError as exc:
            parser.error(str(exc))
        print(f"Recorded {args.assessment} inspection for {args.source_id}")
    elif args.command == "set-claim-review":
        try:
            store.set_claim_review(args.claim_id, args.status, args.reviewer)
        except ValueError as exc:
            parser.error(str(exc))
        print(f"Set {args.claim_id} review status to {args.status}")
    elif args.command == "export-reviewed":
        print(json.dumps(reviewed_projection(store), indent=2, ensure_ascii=False))
    elif args.command == "sync-reviewed":
        token = os.environ.get("SCOFOX_API_TOKEN", "")
        if not args.endpoint:
            parser.error("Set SCOFOX_CONTROL_URL or pass --endpoint")
        if not token:
            parser.error("Set SCOFOX_API_TOKEN in the environment; never pass it as a command-line argument")
        try:
            result = sync_reviewed_knowledge(store, args.endpoint, token)
        except (ValueError, RuntimeError) as exc:
            parser.error(str(exc))
        print(json.dumps(result, indent=2))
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
            elif args.action == "adjust_attribute":
                if args.attribute is None or args.delta is None:
                    raise ValueError("--attribute and --delta are required for adjust_attribute")
                parameters.update(attribute=args.attribute, delta=args.delta)
            elif args.action == "grant_xp":
                if args.amount is None:
                    raise ValueError("--amount is required for grant_xp")
                parameters["amount"] = args.amount
            elif args.action == "unlock_skill":
                if args.skill_id is None:
                    raise ValueError("--skill-id is required for unlock_skill")
                parameters.update(skill_id=args.skill_id, required_level=args.required_level,
                                  cost_xp=args.cost_xp)
            elif args.action == "inventory_change":
                if args.item_id is None or args.delta is None:
                    raise ValueError("--item-id and --delta are required for inventory_change")
                parameters.update(item_id=args.item_id, delta=args.delta, max_stack=args.max_stack)
            elif args.action == "quest_transition":
                if args.quest_id is None or args.status is None:
                    raise ValueError("--quest-id and --status are required for quest_transition")
                parameters.update(quest_id=args.quest_id, status=args.status)
            elif args.action == "combat_attack":
                if args.target_id is None:
                    raise ValueError("--target-id is required for combat_attack")
                parameters.update(target_id=args.target_id, power=args.power, defense=args.defense)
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
