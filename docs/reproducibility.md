# Reproducibility

## Stage the project

Check out [Template commit `87704feae0a4490ef7dad9c931d268e8c30273c2`](https://github.com/docxology/template/tree/87704feae0a4490ef7dad9c931d268e8c30273c2)
in a sibling directory. From the Fourfold checkout, declare its path and run
the same staging order as CI:

```bash
export FOURFOLD_TEMPLATE_ROOT="$(realpath ../template)"
test "$(git -C "$FOURFOLD_TEMPLATE_ROOT" rev-parse HEAD)" = 87704feae0a4490ef7dad9c931d268e8c30273c2
uv sync --locked
uv run python scripts/sync_upstreams.py
uv run python scripts/build_upstream_analysis.py
uv run python scripts/z_generate_manuscript_variables.py
uv run python scripts/build_figures.py
uv run python scripts/build_viewer.py
uv run pytest tests/ --cov=src/fourfold_vision --cov-fail-under=90
uv run python scripts/validate_project.py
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

## Render and inspect

Register the already staged checkout with a separate sidecar root. Run the
two pinned Template stages from the sibling Template checkout:

```bash
project_root="$PWD"
export TEMPLATE_PRIVATE_PROJECTS_ROOT="$(mktemp -d)"
mkdir -p "$TEMPLATE_PRIVATE_PROJECTS_ROOT/working"
ln -s "$project_root" "$TEMPLATE_PRIVATE_PROJECTS_ROOT/working/blake_fourfold_synergetics"
cd "$FOURFOLD_TEMPLATE_ROOT"
uv sync --locked
uv run python -m infrastructure.orchestration link-projects
uv run python scripts/pipeline/stage_03_render.py --project working/blake_fourfold_synergetics --skip-manuscript-hydration
uv run python scripts/pipeline/stage_04_validate.py --project working/blake_fourfold_synergetics
```

Stage 03 consumes the already hydrated manuscript. Repeating hydration
inside Template would invoke its analysis custody check on the external
project link. Review the rendered PDF, HTML and slides with the validation
report and the source-bound rendered-input receipt.

## Evidence and release scope

CI uses the tracked synthetic stand-in for the Fuller section manifest. The
staged preview identifies the fixture on its title and abstract, beside
every section count, and in the aggregate figure and registry. An authorized
private build may select a real metadata-only manifest and verify it against
the pinned private checkout. The project's local validation, Template
checks and public allowlist serve separate purposes. An owner-bound release
requires verification of the real manifest and its rights and provenance.

Return to the project root to run `uv run python scripts/validate_public_release.py`
when auditing an export selection. The allowlist excludes the private manifest,
the aggregate PNG and the upstream analysis. Keep synthetic previews labeled
as such when inspecting the combined exports.
