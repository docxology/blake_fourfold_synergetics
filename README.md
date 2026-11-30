# Fourfold Vision v0.3: William Blake, Buckminster Fuller, and the Geometry of Omnirational Seeing

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.21388457.svg)](https://doi.org/10.5281/zenodo.21388457)
&nbsp;License: [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)

**Cite as:** Friedman, Daniel Ari (2026). *Fourfold Vision: William Blake,
Buckminster Fuller, and the Geometry of Omnirational Seeing.* Version 0.3.0.
<https://doi.org/10.5281/zenodo.21388457>

All versions: [10.5281/zenodo.21388456](https://doi.org/10.5281/zenodo.21388456).
Read the paper online at
[danielarifriedman.com/papers/2026_FourfoldVision](https://danielarifriedman.com/papers/2026_FourfoldVision/).
This repository holds the source that builds the paper; commits after
2026-07-15 revise it beyond version 0.3.0.

This project develops a technical-philosophical paper around Synergetics
University’s Fuller Conjecture: whether a line of reasoning can present
Buckminster Fuller’s Synergetics as a philosophical system. It places William
Blake’s four-fold vision in a qualified structural analogy with tetrahedral totality,
Quadray coordinates,
and the distinction between partial observation and synchronous integration.
The exact formal guardrail is: for a non-degenerate convex tetrahedron and a
strictly exterior camera, one frame exposes exactly 1, 2, or 3 faces—never 4.
Four-face completeness is atlas-level coverage only.

[Documentation and manuscript build](docs/README.md)

Version 0.3 makes that guardrail adversarially checkable. The implementation
recomputes every frame from the supplied model, enforces the one-to-three-face
bound from each frame's outward face-plane orientation (raising on any
violation), covers the canonical one-, two-, and three-face observations,
records orthographic/perspective metadata, and fingerprints generated camera
statistics against the exact model that produced them.

The project is rights-partitioned. Public code dependencies are pinned by
commit; the private `docxology/synergetics` corpus is never redistributed and is
represented only through rights-cleared metadata and derived aggregates, which
are excluded from the public release.

The manuscript now includes a dedicated Kirby Urner/Quadray lineage chapter,
an article-level `data/synergetics_university_ledger.yaml`, and a title-map
contract that keeps headings and anchors synchronized. Urner’s
technical essays are used for coordinate, relational-shape, volume, and
combinatorial background; the Synergetics University articles are used for
the Conjecture’s close reading, media ecology, figure/ground, historical
context, great-circle, tension/integrity, and material-afterlife discussions.
All are citation-only public sources, distinct from the private Fuller corpus
and from the paper’s new interpretive claims.

The Fuller chapter now makes Blake’s “golden string” a carefully bounded
interface metaphor for the golden-thread traversal. The graph exposes two
complementary surfaces: an ordered, source-backed path for readable exposition
and a validated graph retaining branches, tensions, formal tests, and release
limits. The generated `golden_thread_tetrahedron.png` figure places that path
beside a tetrahedral model; the gold line is illustrative, not a literal camera
trajectory or historical Blake evidence.

Runtime prose is hydrated from `src/fourfold_vision/manuscript_variables.py`:
the five warrant classes, face/cardinality bounds, atlas size, visibility
sample, graph path, transition count, and negative-control bins are derived
from the ledgers and executable model before rendering.

## Quick start

See the [pinned Template runbook](docs/reproducibility.md) for staging, rendering, and the synthetic preview scope.

```bash
uv sync
uv run python scripts/sync_upstreams.py
uv run python scripts/build_upstream_analysis.py
uv run python scripts/z_generate_manuscript_variables.py
uv run python scripts/build_figures.py
uv run python scripts/build_viewer.py
uv run python scripts/validate_project.py
uv run python scripts/validate_public_release.py
uv run python scripts/sync_upstreams.py --dry-run
uv run pytest tests/ --cov=src/fourfold_vision --cov-fail-under=90
```

The manuscript is under `docs/manuscript/`, generated figures are under
`output/figures/`, and the browser viewer is written to `output/web/`.
The build currently generates thirteen deterministic registry figures—including
the one/two/three-face cardinality sequence, the Synergetics University role
matrix, and the machine-readable visibility diagnostic—plus a versioned
comprehensive cover image and the interactive viewer, with
`data/claim_ledger.yaml`, `data/cover_manifest.yaml`, and
`data/upstream_metadata_audit.yaml`, and `output/data/provenance_manifest.json`
providing the claim-to-source and ledger-checksum surfaces.

`data/locator_ledger.yaml` distinguishes source reachability from verified
article/edition locators; `data/anchor_baseline.yaml` prevents silent heading
anchor deletion; and `data/public_release_allowlist.yaml` defines the explicit
public selection. The public gate excludes the private Fuller section manifest,
private/raw/provider payloads, and the private upstream analysis; only
registry-listed, rights-safe aggregate figures are allowed into the public
selection.

Publication metadata is renderer-safe: the author ORCID is propagated as the
bare identifier `0000-0001-6232-9096`, and the DOI is
`10.5281/zenodo.21388457` (`doi_status: minted`; concept DOI
`10.5281/zenodo.21388456` always resolves to the latest version). The configured cover at
`paper.cover.image` is the canonical PDF title-page artwork; the Markdown image
is retained for source and HTML readability. Its BeCreative provenance is
recorded in `data/cover_manifest.yaml`, and the artwork is explicitly editorial,
not historical Blake evidence.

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
720 deterministic Fibonacci-sphere directions. It retains zero and four as
negative-control bins but declares the valid exterior domain `{1, 2, 3}`. It is
a formal classifier diagnostic—not a probability model of human vision—and the
manuscript labels it accordingly.

The browser surface is dependency-free and QuadCraft-informed, not a vendored
QuadCraft engine. `output/web/fourfold_viewer_model.js` is a Node-compatible
semantic contract: face-on, edge-oriented, and vertex-oriented presets must
return 1, 2, and 3, while their atlas union returns 4. The HTML viewer adds
keyboard-native controls, live status text, face labels independent of color,
and a static no-JavaScript fallback.

For private corpus verification only, run the explicit section-hash command
with a locally authorized checkout:

```bash
uv run python scripts/verify_private_fuller_sections.py \
  --checkout .cache/upstreams/fuller_synergetics_corpus
```

Render through the sibling template checkout after linking this project:

```bash
cd ../../../template
uv run python -m infrastructure.orchestration link-projects
uv run python scripts/03_render_pdf.py --project working/blake_fourfold_synergetics
```
