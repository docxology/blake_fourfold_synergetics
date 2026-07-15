# Reproducibility

Run the deterministic local sequence from the project root:

```bash
uv sync
uv run python scripts/validate_project.py
uv run python scripts/sync_upstreams.py
uv run python scripts/build_upstream_analysis.py
uv run python scripts/z_generate_manuscript_variables.py
uv run python scripts/build_figures.py
uv run python scripts/build_viewer.py
uv run pytest tests/ --cov=src/fourfold_vision --cov-fail-under=90
```

`build_figures.py` also writes
`output/data/visibility_statistics.json`, a deterministic 720-direction
camera-space diagnostic. `validate_project.py` checks that artifact and the
figure registry in addition to the evidence ledgers.

The optional network check is:

```bash
uv run python scripts/verify_upstream_pins.py --remote
```

The deterministic validator checks the versioned DOI resolution without
network access. To refresh that resolution against live DataCite metadata, run
the opt-in audit from the project root:

```bash
uv run python scripts/verify_upstream_metadata.py
```

Rendering is performed explicitly through the sibling `docxology/template`
checkout after linking the sidecar project.

The private Fuller checkout is optional for public CI. CI acquires and verifies
the four public pins, runs the executable adapters, and validates only the
metadata-only private boundary. A local private build may additionally run
`uv run python scripts/sync_upstreams.py --include-private` when the operator
has appropriate access.
