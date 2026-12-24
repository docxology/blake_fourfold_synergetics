# Reproducibility

## Stage the project

Follow the script sequence below to reproduce CI. For local use from a prepared
Fourfold checkout, `fourfold-figures` combines the figure and viewer build steps,
and `fourfold-validate` runs the same local checks as `scripts/validate_project.py`.
See the [API reference](api/README.md) for command inputs and outputs.

Start in a clean public Fourfold checkout. This selects the tracked
`data/fuller_section_manifest.synthetic.yaml` for the preview. Install uv,
Pandoc, XeLaTeX with the Beamer and BibTeX packages, and Node.js for the
viewer check. The [verification workflow](../.github/workflows/ci.yml)
records the tool setup and execution order.

Put the [pinned Template revision](https://github.com/docxology/template/tree/87704feae0a4490ef7dad9c931d268e8c30273c2)
in a sibling `template` checkout. Use the first three commands to create a
new sibling checkout, then run the rest from the Fourfold root.

```bash
git init -q ../template
git -C ../template fetch --depth 1 https://github.com/docxology/template.git 87704feae0a4490ef7dad9c931d268e8c30273c2
git -C ../template checkout --detach FETCH_HEAD
export FOURFOLD_TEMPLATE_ROOT="$(realpath ../template)"
test "$(git -C "$FOURFOLD_TEMPLATE_ROOT" rev-parse HEAD)" = 87704feae0a4490ef7dad9c931d268e8c30273c2
uv sync --locked
uv run --locked python scripts/sync_upstreams.py
uv run --locked python scripts/build_upstream_analysis.py
uv run --locked python scripts/z_generate_manuscript_variables.py
uv run --locked python scripts/build_figures.py
uv run --locked python scripts/build_viewer.py
uv run --locked pytest tests/ --cov=src/fourfold_vision --cov-fail-under=90
uv run --locked python scripts/validate_project.py
uv run --locked python scripts/validate_public_release.py
node --check output/web/fourfold_viewer_model.js
```

`build_figures.py` also writes
`output/data/visibility_statistics.json`, a deterministic 720-direction
camera-space diagnostic. The local validator requires that file and checks it
alongside the figure registry and evidence ledgers. It checks
`output/data/upstream_analysis.json` when present and can rewrite
`output/data/provenance_manifest.json` before reporting validation errors. The
hydration step requires a healthy upstream analysis. The
[public export check](#evidence-and-release-scope) runs separately.

The optional network check is:

```bash
uv run --locked python scripts/verify_upstream_pins.py --remote
```

The local validator checks that the recorded upstream DOI metadata agrees with
the upstream manifest and citation ledger. Live DataCite resolution is an
opt-in audit from the project root:

```bash
uv run --locked python scripts/verify_upstream_metadata.py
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
uv run --locked python -m infrastructure.orchestration link-projects
uv run --locked python scripts/pipeline/stage_03_render.py --project working/blake_fourfold_synergetics --skip-manuscript-hydration
uv run --locked python scripts/pipeline/stage_04_validate.py --project working/blake_fourfold_synergetics
```

Stage 03 consumes the already hydrated manuscript. Repeating hydration
inside Template would invoke its analysis custody check on the external
project link. Template writes the manuscript preview to
`output/pdf/blake_fourfold_synergetics_combined.pdf`, `output/web/index.html`,
and `output/slides/`. Open `output/web/fourfold_viewer.html` for the interactive
viewer. The viewer build writes its companion `output/web/fourfold_viewer_model.js`.
Review the render with `output/reports/validation_report.json` and
`output/reports/rendered_provenance.json`.

## Evidence and release scope

CI uses the tracked synthetic stand-in for the Fuller section manifest. The
staged preview identifies the fixture on its title and abstract, beside
every section count, and in the aggregate figure and registry. An authorized
private build selects its local metadata-only manifest at
`data/fuller_section_manifest.yaml`. Verify it from the Fourfold root with the
pinned, locally authorized checkout:

```bash
uv run --locked python scripts/verify_private_fuller_sections.py \
  --checkout .cache/upstreams/fuller_synergetics_corpus
```

An owner-bound release requires verification of the manifest and its rights
and provenance. [Owner-edition qualification](https://github.com/docxology/blake_fourfold_synergetics/issues/9)

The [public release allowlist](../data/public_release_allowlist.yaml) selects
files for a separate export audit. It allows the visibility statistics JSON
and its registered figure. Its explicit exclusions include the private
section manifest, the section-aggregate PNG, the upstream analysis JSON,
the render claim ledger, and raw or private data directories. A synthetic
preview can display the labeled fixture aggregate even though the release
allowlist excludes that PNG.

Run `uv run --locked python scripts/validate_public_release.py` from the
project root to inventory the files present at that point. The
[CI workflow](../.github/workflows/ci.yml) runs this audit before Template
renders the preview. The audit checks every tracked and generated file
present against the allowlist, but the tracked release manifest records only
git-tracked paths so it stays a deterministic checkout inventory. Use the
Stage 04 rendered provenance for the new preview and run the release audit
again after rendering if you need an inventory of a final export selection.
`output/reports/artifact_manifest.json` is written by Template Stage 04 for a
rendered build; it inventories generated output and is not tracked because the
source checkout alone cannot reproduce it. CI runs
`scripts/check_manifest_freshness.py` before rebuilding generated artifacts and
fails if the tracked `public_release_manifest.json` drifts from the checkout.
