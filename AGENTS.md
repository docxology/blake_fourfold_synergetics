# AGENTS.md — Fourfold Vision

This project is a private, publication-oriented computational manuscript about
William Blake, Buckminster Fuller, Quadray geometry, and partial observation.
Read this file with `README.md`, `docs/architecture.md`,
`docs/first_principles_reassessment.md`, and the manuscript guidance before
changing project files.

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
- Treat `The Fuller Conjecture` as the golden-thread reception source, not as
  Fuller primary evidence. Use `data/locator_ledger.yaml` for stable locators
  and retrieval status; a reachable URL alone does not verify a claim.
- Treat rights-related claims as a fifth explicit warrant class: metadata and
  release policy do not become evidence for Blake or Fuller history.
- Do not treat a passing validator as a historical warrant: every new claim
  must be assigned an epistemic status and linked to a ledger record.
- Keep generated `output/data/` artifacts reproducible and ignored; generated
  figures remain in `output/figures/` because the publication pipeline requires
  them there.
- Do not run `git add` or `git commit` from the parent sidecar while its
  worktree contains unrelated changes. This project has its own private Git
  remote and is reconciled from this directory.

## Commands

```bash
uv sync
uv run pytest tests/ --cov=src/fourfold_vision --cov-fail-under=90
uv run python scripts/build_figures.py
uv run python scripts/build_viewer.py
uv run python scripts/validate_project.py
uv run python scripts/verify_upstream_metadata.py
uv run python scripts/validate_public_release.py

# Private-only, never for public CI:
uv run python scripts/verify_private_fuller_sections.py --checkout <authorized-checkout>
```

Render through the sibling template checkout, not from this repository's root:

```bash
cd ../../../template
uv run python -m infrastructure.orchestration link-projects
uv run python scripts/03_render_pdf.py --project working/blake_fourfold_synergetics
```

## Conceptual guardrail

For a non-degenerate convex tetrahedron observed by a strictly exterior camera,
each accepted frame must expose exactly one, two, or three faces. The angle
straight on to one face is the one-face case; edge-oriented and vertex-oriented
fixtures provide the two- and three-face cases. Four-face coverage exists only
as the union of an atlas or other invariant representation. It must not be
written as literal simultaneous four-face human visibility, or as a claim that
Blake historically anticipated Quadray.

## Review loop

Use the project’s three-pass review order for substantive changes:

1. Deconstruct the deliverable into source, formal, software, and release
   contracts.
2. Challenge assumptions with malformed inputs, stale artifacts, citation
   drift, rights leakage, and historical overclaim tests.
3. Reconstruct the smallest coherent implementation, then render and verify
   the full artifact through the sibling template checkout.

`verify_local_checkout` and the upstream analysis fail closed on dirty tracked
files, untracked files, nested submodules, and selected-surface content drift.
`validate_public_release.py` is an additional allowlist and rights gate; the
ordinary project validator intentionally remains a private-build validator.
