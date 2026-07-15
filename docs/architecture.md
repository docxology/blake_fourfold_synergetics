# Architecture

The project separates pure computation, source evidence, and rendering.

```text
source/claim/cover ledgers ──> evidence validators ──> provenance manifest
upstream pins ──────────> executable adapters ──> analysis + checksums
                              │
geometry models ──────────────┼──> figure renderers ──> output/figures/
argument graph + channels ────┘
                              └──> browser viewer ──> output/web/
manuscript + bib + variables ────────────────────> template renderer
cover asset + cover manifest ─────────────────────> editorial front matter
camera sampler ──────────────> visibility statistics ──> output/data/
```

The geometry module contains no network or template-infrastructure imports.
Scripts call package functions and write outputs. Private source access is
represented in metadata and derived aggregates; raw private payloads are never
required for the public-safe test suite. The visibility sampler is deterministic
and remote-camera based: it diagnoses the classifier’s face-count distribution
without making a claim about human visual probability.

The verifier surfaces are deliberately layered. Typed model constructors reject
malformed state; pure functions establish geometric and statistical invariants;
ledger validators check provenance and rights; the figure registry checks the
publication surface; and the sibling template performs the final render gates.
