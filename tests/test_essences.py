import copy

import pytest

from project_system.essences import (
    DEFAULT_RARITY_WEIGHTS,
    EssenceRuleError,
    load_essence_catalogue,
    roll_starting_essence,
)


def test_catalogue_contains_all_indexed_names_and_keeps_unknown_unrolled():
    catalogue = load_essence_catalogue()
    tiers = {tier["rarity"]: tier for tier in catalogue["rarity_tiers"]}
    assert [len(tiers[name]["essences"]) for name in ("Common", "Uncommon", "Rare", "Epic", "Legendary", "Unknown")] == [89, 24, 11, 12, 6, 5]
    assert tiers["Unknown"]["roll_eligible"] is False
    assert sum(len(tier["essences"]) for tier in catalogue["rarity_tiers"]) == 147


def test_same_seed_and_catalogue_version_always_roll_same_essence():
    first = roll_starting_essence(20261225)
    second = roll_starting_essence(20261225)
    assert first == second
    assert first.to_dict() == second.to_dict()


def test_roll_records_seed_and_catalogue_provenance():
    result = roll_starting_essence(42)
    assert result.seed == 42
    assert result.catalogue_id == "hwfwm-known-essence-reference"
    assert result.catalogue_version == 1
    assert result.rule_version == 1
    assert result.total_weight == 10000


def test_roll_never_selects_unknown_rarity():
    for seed in range(1000):
        assert roll_starting_essence(seed).essence.rarity != "Unknown"


def test_weights_must_sum_to_ten_thousand():
    with pytest.raises(EssenceRuleError, match="sum to 10000"):
        roll_starting_essence(1, rarity_weights={"Common": 7500, "Uncommon": 1800, "Rare": 500, "Epic": 150, "Legendary": 49})


def test_weights_must_match_eligible_tiers():
    with pytest.raises(EssenceRuleError, match="exactly match"):
        roll_starting_essence(1, rarity_weights={"Common": 10000})


def test_negative_and_boolean_seeds_are_rejected():
    for seed in (-1, True):
        with pytest.raises(EssenceRuleError, match="non-negative integer"):
            roll_starting_essence(seed)


def test_catalogue_duplicate_ids_are_rejected():
    catalogue = copy.deepcopy(load_essence_catalogue())
    catalogue["rarity_tiers"][1]["essences"][0]["id"] = catalogue["rarity_tiers"][0]["essences"][0]["id"]
    with pytest.raises(EssenceRuleError, match="Duplicate essence ID"):
        roll_starting_essence(1, catalogue=catalogue)
