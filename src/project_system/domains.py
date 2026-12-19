"""Canonical research divisions and their evidence-handling focus."""
from dataclasses import dataclass


@dataclass(frozen=True, slots=True)
class ResearchDomain:
    domain_id: str
    title: str
    scope: str
    special_checks: tuple[str, ...]


DOMAINS = {
    "litrpg_systems": ResearchDomain(
        "litrpg_systems", "LitRPG and fictional Systems",
        "Fictional system mechanics, progression, stats, classes, skills, quests, rewards, world rules, and narrative design.",
        ("Keep each work's canon separate from interpretation.", "Do not treat fictional mechanics as real-world evidence.",
         "Track book, chapter, edition, and spoiler scope where known."),
    ),
    "ai_science": ResearchDomain(
        "ai_science", "AI and scientific research",
        "Machine learning, agents, reasoning, memory, continual learning, neuroscience, cognitive science, and computer science.",
        ("Separate demonstrated results from proposals and marketing claims.", "Record benchmark conditions and reproducibility.",
         "Distinguish model knowledge updates from weight training."),
    ),
    "hardware_infrastructure": ResearchDomain(
        "hardware_infrastructure", "Hardware and infrastructure",
        "CPUs, GPUs, accelerators, servers, distributed systems, networking, robotics, sensors, energy, and cooling.",
        ("Record model, generation, workload, units, and measurement conditions.",
         "Distinguish vendor specifications from independent benchmarks.",
         "Include power, thermal, cost, and reliability constraints."),
    ),
    "unexplained_phenomena": ResearchDomain(
        "unexplained_phenomena", "Supernatural and unexplained phenomena",
        "UAP, extraterrestrial-life claims, ghosts, psychic phenomena, paranormal reports, and unresolved observations.",
        ("Document that a report exists without assuming its proposed explanation is true.",
         "Separate first-hand testimony, records, measurements, and speculation.",
         "Include conventional explanations and unresolved gaps."),
    ),
    "history_mythology_esoteric": ResearchDomain(
        "history_mythology_esoteric", "History, mythology, and esoteric traditions",
        "Archaeology, ancient civilizations, history, mythology, folklore, religion, magic, alchemy, and occult traditions.",
        ("Distinguish primary sources, later retellings, and modern reconstructions.",
         "Respect cultural and historical context.", "Do not present symbolic or religious claims as experimentally verified facts."),
    ),
}


def get_domain(domain_id: str) -> ResearchDomain:
    try:
        return DOMAINS[domain_id]
    except KeyError as exc:
        raise ValueError(f"Unknown research domain: {domain_id}") from exc
