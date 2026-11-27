# Appendix: Evidence Obligations, Claim Types, and Release States {#sec:appendix_schema}

The paper’s central analogy is easiest to audit when its obligations are
written as a small schema. The following table is the interpretive contract
implemented by the project rather than a claim about the structure of Blake’s
or Fuller’s thought.

| Claim type | Required support | Executable check | Release state |
| --- | --- | --- | --- |
| Historical | Primary text, image, manuscript record, or source-owned catalogue plus an explicit edition/scope | Citation key and source-ledger resolution | Citation or rights-cleared source only |
| Scholarly context | Identifiable secondary scholarship or prior paper with a stated role | Bibliography and citation-ledger resolution | Public citation metadata |
| Formal | Definitions, equations, declared coordinate convention, and invariant | Rational arithmetic, round-trip, volume, and observability tests | Generated result with source code |
| Software | Pinned revision, selected API surface, checksum, and real execution | Upstream analysis and pin validation | Public adapter and metadata; no vendored engine |
| Interpretive | Explicit status as analogy or project construct, with source keys on both sides of the bridge | Claim ledger, channel mapping, and argument-graph validation | Public prose with qualifications |
| Rights/provenance | Visibility, payload status, decision, and release boundary | Rights gate, private-manifest, and checksum validation | Public-safe aggregate or private-only metadata |

Two negative controls follow from this schema. First, a row of the visibility
matrix may never contain {{FACE_COUNT}} visible faces, even though the atlas-level union
may contain all {{FACE_COUNT}}. Second, a generated cover may never be cited as evidence
for Blake, Fuller, or Quadray. These controls preserve the paper’s distinction
between seeing a relation clearly and claiming that the relation is historical
fact.

The schema also explains why the paper keeps a golden thread alongside the
full graph. A reader needs a sequential route, but a scholarly claim needs to
retain its alternate sources, objections, epistemic status, and release limits.
The path is therefore an interface to the evidence state, not a substitute for
it.

## Formal Proof and Ablation Obligations

The formal proof in the geometry chapter is the general warrant for the
{{VALID_FRAME_CARDINALITIES}}-face result. The generated tests are narrower: they instantiate
translated, scaled, reflected, skew, and rational tetrahedra, compare
orthographic and pinhole projections, reject interior and hull cameras, and
verify that the atlas union—not a frame—can equal {{FACE_COUNT}}. The tests are therefore
executions of a proved proposition, not a replacement for the proof.

The ablation table in the discussion chapter is the corresponding interpretive
control. It prevents the paper from smuggling historical necessity into a
successful software demonstration: the abstract {{CHANNEL_COUNT}}-channel state preserves
the semantic idea without any tetrahedral geometry, while the planar model
preserves {{CHANNEL_COUNT}}-way indexing without the three-dimensional face-plane identity.
