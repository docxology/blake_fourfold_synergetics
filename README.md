# Fourfold Vision: William Blake, Buckminster Fuller, and the Geometry of Omnirational Seeing

This project develops a technical-philosophical paper around the Fuller
Conjecture: a line of reasoning can present Buckminster Fuller’s Synergetics as
a philosophical system. It places William Blake’s four-fold vision in a
qualified structural analogy with tetrahedral totality, Quadray coordinates,
and the distinction between partial observation and synchronous integration.

The project is private-first. Public code dependencies are pinned by commit;
the private `docxology/synergetics` corpus is represented only through
rights-cleared metadata and derived aggregates.

The manuscript now includes a dedicated Kirby Urner/Quadray lineage chapter
and a related-scholarship cluster around the Fuller Conjecture. Urner’s
technical essays are used for coordinate, relational-shape, volume, and
combinatorial background; the Synergetics University articles are used for
the Conjecture’s close reading, media ecology, figure/ground, historical
context, great-circle, tension/integrity, and material-afterlife discussions.
All are citation-only public sources, distinct from the private Fuller corpus
and from the paper’s new interpretive claims.

## Quick start

```bash
uv sync
uv run python scripts/sync_upstreams.py
uv run python scripts/build_upstream_analysis.py
uv run python scripts/z_generate_manuscript_variables.py
uv run python scripts/build_figures.py
uv run python scripts/build_viewer.py
uv run python scripts/validate_project.py
uv run python scripts/sync_upstreams.py --dry-run
uv run pytest tests/ --cov=src/fourfold_vision --cov-fail-under=90
```

The manuscript is under `manuscript/`, generated figures are under
`output/figures/`, and the browser viewer is written to `output/web/`.
The build currently generates ten deterministic registry figures, a versioned
comprehensive cover image, a machine-readable visibility diagnostic, and the interactive viewer, with
`data/claim_ledger.yaml`, `data/cover_manifest.yaml`, and
`data/upstream_metadata_audit.yaml`, and `output/data/provenance_manifest.json`
providing the claim-to-source and ledger-checksum surfaces.

## Upstream surfaces

- `docxology/blake` supplies the rights-aware corpus contract.
- `docxology/QuadMath` supplies Quadray and exact-volume precedents.
- `docxology/symergetics` supplies rational/all-integer Synergetics utilities.
- `docxology/QuadCraft` supplies browser projection and coordinate-overlay
  precedents.
- Private `docxology/synergetics` supplies Fuller section and figure provenance.

The executable analysis report at `output/data/upstream_analysis.json` records
selected-surface checksums and real calculations from each public checkout.
See `data/upstream_manifest.yaml`, `data/upstream_surface_manifest.yaml`,
`data/upstream_metadata_audit.yaml`, and
`docs/provenance.md` for the release boundary. The latest adversarial review
and its concrete verifier repairs are recorded in `docs/reassessment.md` and
`docs/first_principles_reassessment.md`.

## Verification layers

The project’s tests are intentionally modular: geometry/model contracts,
camera-space statistics, evidence and rights ledgers, argument-graph validity,
publication artifacts, and the CLI are tested separately. The GitHub Actions
workflow runs the public-upstream acquisition and the same no-mock test gate;
private corpus access is never required for CI.

The new `output/data/visibility_statistics.json` is a finite diagnostic over
720 deterministic Fibonacci-sphere directions. It reports the distribution of
one, two, and three visible faces for remote camera directions. It is a formal
classifier diagnostic—not a probability model of human vision—and the
manuscript labels it accordingly.
