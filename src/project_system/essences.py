"""Seeded, versioned starting-essence selection for RPG game adapters.

The catalogue contains names and rarity labels only. It intentionally does not
infer abilities, attributes, or combat effects from essence names.
"""
from __future__ import annotations

import hashlib
import json
from dataclasses import dataclass
from importlib.resources import files
from typing import Any

STARTING_ESSENCE_RULE_VERSION = 1
DEFAULT_RARITY_WEIGHTS: dict[str, int] = {
    "Common": 7500,
    "Uncommon": 1800,
    "Rare": 500,
    "Epic": 150,
    "Legendary": 50,
}


class EssenceRuleError(ValueError):
    """Invalid essence catalogue, weights, or roll input."""


@dataclass(frozen=True, slots=True)
class Essence:
    essence_id: str
    name: str
    rarity: str


@dataclass(frozen=True, slots=True)
class StartingEssenceRoll:
    essence: Essence
    seed: int
    rarity_weight: int
    total_weight: int
    catalogue_id: str
    catalogue_version: int
    rule_version: int = STARTING_ESSENCE_RULE_VERSION

    @property
    def tier_chance_percent(self) -> float:
        return self.rarity_weight / self.total_weight * 100

    def to_dict(self) -> dict[str, Any]:
        return {
            "essence_id": self.essence.essence_id,
            "essence_name": self.essence.name,
            "rarity": self.essence.rarity,
            "seed": self.seed,
            "rarity_weight": self.rarity_weight,
            "total_weight": self.total_weight,
            "catalogue_id": self.catalogue_id,
            "catalogue_version": self.catalogue_version,
            "rule_version": self.rule_version,
        }


def load_essence_catalogue() -> dict[str, Any]:
    """Load the packaged, name-and-rarity-only reference catalogue."""
    try:
        return json.loads(files("project_system").joinpath("essence_catalogue.json").read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        raise EssenceRuleError("Unable to load the essence catalogue") from exc


def _eligible_pools(catalogue: dict[str, Any]) -> dict[str, list[Essence]]:
    tiers = catalogue.get("rarity_tiers")
    if not isinstance(tiers, list):
        raise EssenceRuleError("Catalogue rarity_tiers must be a list")
    pools: dict[str, list[Essence]] = {}
    seen: set[str] = set()
    for tier in tiers:
        if not isinstance(tier, dict):
            raise EssenceRuleError("Each rarity tier must be an object")
        rarity = tier.get("rarity")
        items = tier.get("essences")
        if not isinstance(rarity, str) or not rarity or not isinstance(items, list):
            raise EssenceRuleError("Each tier needs a rarity and essence list")
        if not tier.get("roll_eligible", False):
            continue
        pool: list[Essence] = []
        for item in items:
            if not isinstance(item, dict):
                raise EssenceRuleError("Essence entries must be objects")
            essence_id, name = item.get("id"), item.get("name")
            if not isinstance(essence_id, str) or not essence_id or not isinstance(name, str) or not name:
                raise EssenceRuleError("Each essence needs a non-empty id and name")
            if essence_id in seen:
                raise EssenceRuleError(f"Duplicate essence ID: {essence_id}")
            seen.add(essence_id)
            pool.append(Essence(essence_id, name, rarity))
        if pool:
            if rarity in pools:
                raise EssenceRuleError(f"Duplicate rarity tier: {rarity}")
            pools[rarity] = pool
    if not pools:
        raise EssenceRuleError("Catalogue has no roll-eligible essences")
    return pools


def _bounded_hash_roll(seed: int, catalogue_version: int, draw: int, upper: int) -> int:
    """Portable SHA-256 counter roll with rejection sampling (no modulo bias)."""
    if upper < 1:
        raise EssenceRuleError("Roll bound must be positive")
    ceiling = (1 << 64) - ((1 << 64) % upper)
    counter = 0
    while True:
        payload = f"project-system-starting-essence|{STARTING_ESSENCE_RULE_VERSION}|{catalogue_version}|{seed}|{draw}|{counter}"
        value = int.from_bytes(hashlib.sha256(payload.encode("utf-8")).digest()[:8], "big")
        if value < ceiling:
            return value % upper
        counter += 1


def roll_starting_essence(
    seed: int,
    *,
    catalogue: dict[str, Any] | None = None,
    rarity_weights: dict[str, int] | None = None,
) -> StartingEssenceRoll:
    """Select one starting essence deterministically from a game seed.

    Rarity is selected first, then an essence is selected uniformly within that
    rarity. Save the returned record with the player-creation event; never call
    this again during save/load or replay.
    """
    if not isinstance(seed, int) or isinstance(seed, bool) or seed < 0:
        raise EssenceRuleError("Seed must be a non-negative integer")
    data = catalogue if catalogue is not None else load_essence_catalogue()
    pools = _eligible_pools(data)
    weights = dict(DEFAULT_RARITY_WEIGHTS if rarity_weights is None else rarity_weights)
    if set(weights) != set(pools):
        raise EssenceRuleError("Rarity weights must exactly match roll-eligible catalogue tiers")
    if any(not isinstance(weight, int) or isinstance(weight, bool) or weight < 0 for weight in weights.values()):
        raise EssenceRuleError("Rarity weights must be non-negative integers")
    total = sum(weights.values())
    if total != 10000:
        raise EssenceRuleError("Starting rarity weights must sum to 10000")
    if any(weights[rarity] == 0 for rarity in pools):
        # A tier may intentionally be disabled with weight zero.
        pass
    version = data.get("catalogue_version")
    catalogue_id = data.get("catalogue_id")
    if not isinstance(version, int) or version < 1 or not isinstance(catalogue_id, str) or not catalogue_id:
        raise EssenceRuleError("Catalogue ID and positive version are required")

    rarity_roll = _bounded_hash_roll(seed, version, 0, total)
    selected_rarity = ""
    for rarity, weight in weights.items():
        if rarity_roll < weight:
            selected_rarity = rarity
            break
        rarity_roll -= weight
    if not selected_rarity:
        raise EssenceRuleError("Rarity weights did not select a tier")
    pool = pools[selected_rarity]
    essence_index = _bounded_hash_roll(seed, version, 1, len(pool))
    return StartingEssenceRoll(
        essence=pool[essence_index],
        seed=seed,
        rarity_weight=weights[selected_rarity],
        total_weight=total,
        catalogue_id=catalogue_id,
        catalogue_version=version,
    )
