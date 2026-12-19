# Habitat ecology simulation

The initial ecology model advances simple species populations and habitat resources using deterministic integer arithmetic. It is a game-world abstraction, not a validated ecological forecasting model.

## Inputs

- Habitat food and water resource pools.
- Species population, carrying capacity, birth rate, mortality rate, and per-individual resource needs.
- A configurable seasonal growth modifier.

## Outputs

- Births, deaths, migration pressure, and resulting population for each species.
- Remaining food and water.
- Transparent reason tags such as food scarcity, water scarcity, high population density, and migration activity.

The report's encounter tags can be passed into the context-aware encounter director. This connects ecology to world events without allowing encounter prose to change the simulated population.

## Limitations

This is intentionally a small deterministic model. It does not represent age structures, disease, genetics, trophic webs, weather simulation, spatial movement, or empirically calibrated species parameters. Use it as configurable game logic only; do not present its outputs as real ecological predictions.
