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
preserving explicit anchors. `docs/manuscript/config.yaml` is the renderer-facing
source for the cover path, ORCID, and empty forthcoming DOI state.
`manuscript_variables.py` derives project counts, cardinalities, graph paths,
warrant labels, and negative-control bins from those contracts; the manuscript
does not manually repeat runtime statistics such as the sample size, graph
output count, or five-type warrant taxonomy.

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

The argument graph has two deliberately different outputs. The extraction
surface returns the declared golden-thread path: a sequential interface for
reading the Fuller Conjecture, Blake comparison, formal bridge, atlas, fonds,
and limits. The validation surface checks that every path transition is an
actual declared edge, that every node is source-backed, and that the path has
not acquired a duplicate or unknown node. Blake’s golden string in
*Jerusalem*, plate 77, supplies the qualified traversal metaphor; the graph
and its registry provide the software boundary. A path is therefore readable
without becoming the graph’s exhaustive ontology.

The verifier surfaces are deliberately layered. Typed model constructors reject
malformed state; pure functions establish geometric and statistical invariants;
ledger validators check provenance and rights; the figure registry checks the
publication surface; and the sibling template performs the final render gates.
