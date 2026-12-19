"""Deterministic habitat ecology model for population and resource pressure."""
from __future__ import annotations

from dataclasses import dataclass, field


@dataclass(frozen=True, slots=True)
class SpeciesPopulation:
    species_id: str
    population: int
    carrying_capacity: int
    birth_rate_per_1000: int
    mortality_per_1000: int
    food_need: int = 1
    water_need: int = 1

    def __post_init__(self) -> None:
        if not self.species_id.strip() or self.population < 0 or self.carrying_capacity < 1:
            raise ValueError("Species identity, population, or capacity is invalid")
        if self.population > self.carrying_capacity:
            raise ValueError("Population cannot exceed carrying capacity at initialisation")
        if not 0 <= self.birth_rate_per_1000 <= 1000 or not 0 <= self.mortality_per_1000 <= 1000:
            raise ValueError("Rates must be between 0 and 1000 per thousand")
        if self.food_need < 0 or self.water_need < 0:
            raise ValueError("Resource needs cannot be negative")


@dataclass(frozen=True, slots=True)
class HabitatState:
    habitat_id: str
    food: int
    water: int
    species: tuple[SpeciesPopulation, ...] = ()
    season: str = "temperate"

    def __post_init__(self) -> None:
        if not self.habitat_id.strip() or self.food < 0 or self.water < 0:
            raise ValueError("Habitat identity and resources must be valid")
        ids = [s.species_id for s in self.species]
        if len(ids) != len(set(ids)):
            raise ValueError("Species IDs must be unique")


@dataclass(frozen=True, slots=True)
class SpeciesChange:
    species_id: str
    before: int
    births: int
    deaths: int
    migration: int
    after: int
    reasons: tuple[str, ...]


@dataclass(frozen=True, slots=True)
class EcologyReport:
    habitat_id: str
    season: str
    food_before: int
    food_after: int
    water_before: int
    water_after: int
    changes: tuple[SpeciesChange, ...]
    encounter_tags: tuple[str, ...]


class EcologyEngine:
    """Advances populations with transparent integer arithmetic and no hidden randomness."""

    def advance(self, habitat: HabitatState, *, seasonal_growth_per_1000: int = 0) -> tuple[HabitatState, EcologyReport]:
        if not -1000 <= seasonal_growth_per_1000 <= 1000:
            raise ValueError("Seasonal growth modifier must be between -1000 and 1000")
        food_left, water_left = habitat.food, habitat.water
        changes: list[SpeciesChange] = []
        next_species: list[SpeciesPopulation] = []
        tags: set[str] = set()
        for species in sorted(habitat.species, key=lambda item: item.species_id):
            before = species.population
            reasons: list[str] = []
            food_need = before * species.food_need
            water_need = before * species.water_need
            food_shortage = max(0, food_need - food_left)
            water_shortage = max(0, water_need - water_left)
            if food_shortage:
                reasons.append("food_scarcity")
                tags.add("food_scarcity")
            if water_shortage:
                reasons.append("water_scarcity")
                tags.add("water_scarcity")
            if before >= species.carrying_capacity:
                reasons.append("carrying_capacity_reached")
                tags.add("high_population_density")
            adjusted_birth_rate = max(0, min(1000, species.birth_rate_per_1000 + seasonal_growth_per_1000))
            births = min(
                species.carrying_capacity - before,
                before * adjusted_birth_rate // 1000
            )
            scarcity_permille = 0
            if food_need:
                scarcity_permille += food_shortage * 500 // food_need
            if water_need:
                scarcity_permille += water_shortage * 500 // water_need
            scarcity_permille = min(1000, scarcity_permille)
            effective_mortality = min(1000, species.mortality_per_1000 + scarcity_permille)
            deaths = min(before + births, (before + births) * effective_mortality // 1000)
            after_birth_death = before + births - deaths
            migration_pressure = max(food_shortage, water_shortage)
            migration = min(after_birth_death, migration_pressure // max(1, species.food_need, species.water_need))
            if migration:
                reasons.append("resource_driven_migration")
                tags.add("migration_activity")
            after = after_birth_death - migration
            if food_need:
                food_left = max(0, food_left - min(food_left, after * species.food_need))
            if water_need:
                water_left = max(0, water_left - min(water_left, after * species.water_need))
            next_species.append(SpeciesPopulation(
                species.species_id, after, species.carrying_capacity,
                species.birth_rate_per_1000, species.mortality_per_1000,
                species.food_need, species.water_need
            ))
            changes.append(SpeciesChange(species.species_id, before, births, deaths,
                                         migration, after, tuple(reasons)))
        if any(c.births for c in changes):
            tags.add("breeding_activity")
        new_habitat = HabitatState(habitat.habitat_id, food_left, water_left,
                                   tuple(next_species), habitat.season)
        report = EcologyReport(
            habitat.habitat_id, habitat.season, habitat.food, food_left,
            habitat.water, water_left, tuple(changes), tuple(sorted(tags))
        )
        return new_habitat, report
