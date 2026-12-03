# scripts/ — thin orchestration

Builders (`build_figures.py`, `build_upstream_analysis.py`, `build_viewer.py`), validators
(`validate_project.py`, `validate_public_release.py`), upstream checks
(`verify_upstream_metadata.py`, `verify_upstream_pins.py`, `sync_upstreams.py`), the
private-only section checker, and the `z_` generator.

## Rules

- **Thin only.** Mathematical and evidentiary logic lives in `src/fourfold_vision/`; a script
  that decides something is a defect.
- **Figures go to `output/figures/`**, and a manuscript path must use
  `../../output/figures/<name>.png`; generated `output/data/` is reproducible and ignored.
- **Never copy a complete upstream repository in.** `sync_upstreams.py` and the pin verifiers
  work from `data/upstream_manifest.yaml`.
- **`verify_private_fuller_sections.py` is private-only** and never runs in public CI.
- **Hydrate after upstream analysis.** Run `z_generate_manuscript_variables.py`
  after `build_upstream_analysis.py` and before Template Stage 03. The project
  figures and viewer also need to be ready before Stage 03.
- Follow the [reproducibility guide](../docs/reproducibility.md) for the
  pinned Template stages after project hydration.
