# src/ — the mathematics and the evidence logic

`src/fourfold_vision/`: `geometry.py` and `models.py` (Quadray and partial-observation
mathematics), `statistics.py`, `evidence.py`, `argument_graph.py`, `figures.py`,
`manuscript_variables.py`, `release.py` and the `cli.py` entry point.

## Rules

- **Mathematical and evidentiary logic lives here**, and nowhere else; `scripts/` orchestrates.
- **Name the warrant class in the API.** A function that produces a mathematical result should
  not be usable as if it produced a historical one; `evidence.py` and `argument_graph.py` are
  where a claim's status is assigned and linked to its ledger record.
- **A passing validator is not a historical warrant.** Validation checks form, not
  historicity.
- **Keep generated artifacts reproducible**: `output/data/` is regenerated, `output/figures/`
  stays because the publication pipeline requires it there.
- Real deterministic fixtures, no mocks. Coverage floor: 90% on `src/fourfold_vision`.
