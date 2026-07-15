# Architecture

The project separates pure computation, source evidence, and rendering.

```text
source/claim/article/title/cover ledgers ──> evidence validators ──> provenance manifest
upstream pins ──────────> executable adapters ──> analysis + checksums
                              │
geometry models ──────────────┼──> figure renderers ──> output/figures/
argument graph + channels ────┘
                              └──> browser viewer ──> output/web/
manuscript + bib + variables ────────────────────> template renderer
cover asset + cover manifest ─────────────────────> editorial front matter
camera sampler ──────────────> visibility statistics ──> output/data/
allowlist + rights matrix ───> public release manifest ─> output/reports/
```

The geometry module contains no network or template-infrastructure imports.
Scripts call package functions and write outputs. Private source access is
represented in metadata and derived aggregates; raw private payloads are never
required for the public-safe test suite. The visibility sampler is deterministic
and remote-camera based: it diagnoses the classifier’s face-count distribution
without making a claim about human visual probability.

`data/synergetics_university_ledger.yaml` assigns each reception article a
canonical URL, role, manuscript reach, claim IDs, and quote/argument locators.
The Fuller Conjecture is its anchor and its URL is a publication contract.
`data/title_map.yaml` is the source of truth for manuscript H1/H2 titles while
preserving explicit anchors. `manuscript/config.yaml` is the renderer-facing
source for the cover path, ORCID, and empty forthcoming DOI state.

`TetrahedronModel.is_exterior_camera` rejects interior and hull-boundary
locations. The canonical fixtures are face-on (1), edge-oriented (2), and
vertex-oriented (3). `ObservationFrame` rejects cardinality 0 and 4, while
`FourfoldAtlas` may legitimately reconstruct cardinality 4 through a union.

The frame verifier recomputes visibility and projection from the model rather
than trusting serialized face labels. `compute_frame_observability` is strict
about one frame; `compute_atlas_coverage` is the only four-face operation.
Statistics persist the model vertices, centroid, safe remote radius, signature,
and generation fingerprint so a plausible-looking but forged distribution
cannot pass structural validation.

The verifier surfaces are deliberately layered. Typed model constructors reject
malformed state; pure functions establish geometric and statistical invariants;
ledger validators check provenance and rights; the figure registry checks the
publication surface; and the sibling template performs the final render gates.
