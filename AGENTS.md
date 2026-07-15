# AGENTS.md — Fourfold Vision

This project is a private, publication-oriented computational manuscript about
William Blake, Buckminster Fuller, Quadray geometry, and partial observation.
Read this file with `README.md`, `docs/architecture.md`, and the manuscript
guidance before changing project files.

## Boundaries

- Keep mathematical and evidentiary logic in `src/fourfold_vision/`.
- Keep `scripts/` thin: orchestration only, with no duplicated domain logic.
- Do not copy complete upstream repositories into this project.
- Use `data/upstream_manifest.yaml` for pinned public adapters and private-source
  provenance. Never publish the private Synergetics corpus or unlicensed source
  payloads.
- Write generated figures to `output/figures/`; manuscript paths must use
  `../output/figures/<name>.png`.
- Use Pandoc citations (`[@key]`) and labeled cross-references in Markdown.
- Use real deterministic fixtures and no mocks in tests.
- Preserve the distinction between historical evidence, mathematical results,
  interpretive analogy, and software output.

## Commands

```bash
uv sync
uv run pytest tests/ --cov=src/fourfold_vision --cov-fail-under=90
uv run python scripts/build_figures.py
uv run python scripts/build_viewer.py
uv run python scripts/validate_project.py
```

Render through the sibling template checkout, not from this repository's root:

```bash
cd ../../../template
uv run python -m infrastructure.orchestration link-projects
uv run python scripts/03_render_pdf.py --project working/blake_fourfold_synergetics
```

## Conceptual guardrail

The tetrahedron analogy means that a complete invariant or atlas can preserve
four aspects while each ordinary perspective remains partial. It must not be
written as the literal claim that a person can visually see four tetrahedral
faces at once, or that Blake historically anticipated Quadray.
