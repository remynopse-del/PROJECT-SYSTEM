import pytest
from project_system.ecology import EcologyEngine, HabitatState, SpeciesPopulation


def test_ecology_advance_is_deterministic_and_tracks_resources():
    habitat = HabitatState("green-valley", food=100, water=100, species=(
        SpeciesPopulation("deer", 20, 100, 100, 20, food_need=2, water_need=1),
    ), season="spring")
    engine = EcologyEngine()
    first, report_a = engine.advance(habitat, seasonal_growth_per_1000=50)
    second, report_b = engine.advance(habitat, seasonal_growth_per_1000=50)
    assert first == second
    assert report_a == report_b
    assert report_a.changes[0].births == 3
    assert report_a.food_after < habitat.food
    assert report_a.water_after < habitat.water


def test_resource_scarcity_causes_mortality_and_migration_signals():
    habitat = HabitatState("dry-basin", food=0, water=0, species=(
        SpeciesPopulation("antelope", 40, 100, 0, 10, food_need=1, water_need=1),
    ))
    updated, report = EcologyEngine().advance(habitat)
    change = report.changes[0]
    assert change.deaths > 0
    assert change.migration > 0
    assert "food_scarcity" in report.encounter_tags
    assert "water_scarcity" in report.encounter_tags
    assert "migration_activity" in report.encounter_tags
    assert updated.species[0].population == change.after


def test_species_and_habitat_inputs_are_validated():
    with pytest.raises(ValueError):
        SpeciesPopulation("deer", 120, 100, 10, 10)
    with pytest.raises(ValueError):
        HabitatState("bad", -1, 10)
    with pytest.raises(ValueError):
        EcologyEngine().advance(HabitatState("valley", 1, 1), seasonal_growth_per_1000=1001)


def test_species_order_does_not_change_report():
    deer = SpeciesPopulation("deer", 10, 50, 50, 10)
    fox = SpeciesPopulation("fox", 5, 20, 30, 20)
    a = HabitatState("wood", 100, 100, (deer, fox))
    b = HabitatState("wood", 100, 100, (fox, deer))
    assert EcologyEngine().advance(a) == EcologyEngine().advance(b)
