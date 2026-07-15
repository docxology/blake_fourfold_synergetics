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
