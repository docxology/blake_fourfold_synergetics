# scripts/ — thin orchestration

Builders (`build_figures.py`, `build_upstream_analysis.py`, `build_viewer.py`), validators
(`validate_project.py`, `validate_public_release.py`), upstream checks
(`verify_upstream_metadata.py`, `verify_upstream_pins.py`, `sync_upstreams.py`), the
private-only section checker, and the `z_` generator.

## Rules

- **Thin only.** Mathematical and evidentiary logic lives in `src/fourfold_vision/`; a script
  that decides something is a defect.
- **Figures go to `output/figures/`**, and a manuscript path must use
  `../output/figures/<name>.png`; generated `output/data/` is reproducible and ignored.
- **Never copy a complete upstream repository in.** `sync_upstreams.py` and the pin verifiers
  work from `data/upstream_manifest.yaml`.
- **`verify_private_fuller_sections.py` is private-only** and never runs in public CI.
- **The `z_` generators run last.** `z_generate_manuscript_variables.py` runs after the
  builders whose artifacts it reads.
- Render through the sibling template checkout, not from this repository's root:
  `cd ../../../template && uv run python -m infrastructure.orchestration link-projects`, then
  `uv run python scripts/03_render_pdf.py --project working/blake_fourfold_synergetics`.
