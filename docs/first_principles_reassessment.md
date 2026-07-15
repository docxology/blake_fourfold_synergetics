# First-principles and RedTeam reassessment

This document records the review that preceded the current hardening pass. It
is both a research note and a maintenance contract: the project should remain
auditable as the manuscript grows.

## Deconstruct: what is actually being built?

The project has four coupled deliverables:

1. A source ledger that distinguishes Blake primary texts, Fuller primary and
   corpus evidence, prior interpretive work, public software, and new claims.
2. An exact/rational geometry model that makes the tetrahedron analogy
   falsifiable at the level of coordinates, volumes, face indexing, and
   visibility.
3. An executable atlas and browser surface that make partial observation and
   cross-view reconstruction inspectable.
4. A private-first publication artifact whose rights boundary is encoded in
   manifests, checksums, figure metadata, and release gates.

The golden thread is therefore an interface between a non-linear evidence graph
and a readable traversal. It is not a claim that Fuller's work has one natural
linear order, and it is not a claim that Blake possessed Quadray mathematics.

## Hard constraints

The following are non-negotiable:

- A single ordinary perspective is never labeled as simultaneous four-face
  visibility.
- Historical, formal, interpretive, and software claims carry separate status.
- Quadray/Cartesian conversions preserve the declared rational invariants.
- Unit conventions are explicit: the local basis tetrahedron has Cartesian
  volume $8/3$, while Synergetics' IVM unit tetrahedron is normalized to $1$.
- Public artifacts cannot contain private Fuller text, raw provider payloads, or
  unlicensed figures.
- Upstream revisions, DOI choices, checksums, and selected APIs are versioned.
- Generated manuscript tokens, figure registries, and statistics must be
  reproducible from source.

## Soft constraints and assumptions challenged

The visual atlas, four-channel map, and “synchronous omni-rational form” are
productive constructs, but they are not historical discoveries. Urner's essays
provide a technical and pedagogical lineage for Quadray—tetrahedral rays,
orientation and scale conventions, relational shape tables, and volume—not a
bridge from Blake's eighteenth-century poetics to a later coordinate system.
Likewise, the Substack *Fuller Conjecture* cluster is treated as a contemporary
interpretive conversation about presenting Synergetics as a philosophical
system, not as a substitute for Fuller's primary corpus.

The camera-space statistic is deliberately modest. A deterministic
Fibonacci-sphere sample is a diagnostic of the classifier; it is not a sample of
human observers, a psychophysical result, or a probability law for seeing.

## Parallel vector audit

The second RedTeam pass tested the same thesis in four independent directions.
The project is release-ready only when all four remain qualified.

| Vector | What can be warranted | Failure mode | Repair in this revision |
| --- | --- | --- | --- |
| Historical | Blake’s 1802 letter, Blake scholarship, Fuller’s published corpus, Urner’s technical essays, and the contemporary Synergetics University conversation each support claims in their own register. | Structural resemblance is inflated into influence, anticipation, or shared doctrine. | Citation ledger roles, explicit epistemic status, Calè/Groves counterweight, and repeated historical-gap language. |
| Mathematical | Exact-compatible Quadray round trips, declared volume conventions, face-normal visibility, atlas coverage, and the remote-camera count diagnostic are executable formal results. | A unit convention or finite sample is mistaken for a universal ontology or a theory of perception. | Scale law, coordinate-convention figure, remote-camera method, `formal_diagnostic_only` JSON status, and negative controls. |
| Software | Public upstream pins, selected surfaces, checksums, adapter execution, typed models, figure registry, and no-mock coverage are reproducible engineering claims. | A stale generated artifact or unavailable private checkout is allowed to look like a successful source reconstruction. | Fresh public CI, fail-closed registry/statistics validators, private metadata-only handling, and explicit cache/pin reports. |
| Release ethics | A private-first artifact can disclose code, provenance, aggregates, and generated figures while withholding private corpus payloads. | Rights status is treated as clerical detail, or an aggregate is used to imply access to text that was not released. | Rights gate, private corpus manifest, proprietary project license, public-release failure tests, and manuscript scope statements. |

The vectors converge on one conclusion: comprehensivity is a property of the
whole accountable representation, not of the most elegant diagram. A diagram
that is mathematically exact but historically overclaimed is not omnirational;
neither is a well-cited essay whose generated figures cannot be regenerated.

## RedTeam findings and repairs

The adversarial pass found five ways a fluent paper could appear stronger than
its implementation:

- Direct construction of typed models could bypass shape, finiteness, or
  provenance checks. Constructors now validate channels, camera coordinates,
  projected vertices, exact-compatible tetrahedron coordinates, and atlas frame
  types.
- A generated figure registry could become stale while the images still
  existed. The package now validates registry membership, captions, filenames,
  deterministic metadata, and file sizes.
- A numerical visualization could be mistaken for a result about human vision.
  The statistic, its JSON artifact, captions, manuscript text, and tests all
  carry the `formal_diagnostic_only` boundary.
- An evidence validator could fail unclearly on malformed YAML records.
  Ledger validators now report non-mapping records as errors instead of
  throwing an incidental attribute error; repositories and source scopes are
  checked as well.
- The project had no fresh-checkout CI contract. A private-repository workflow
  now acquires only public upstream pins, runs the real adapters and no-mock
  coverage gate, and leaves private corpus access optional.

## Reconstructed operating rule

Every extension should pass the following chain:

```text
claim → source/status → formal or interpretive operation → generated artifact
     → validator/test → manuscript caption → rights/release decision
```

If one arrow is missing, the extension remains a draft rather than silently
becoming part of the golden thread. This is the project’s operational meaning
of synchronous omni-rational form: not omniscience, but simultaneous retention
of aspect, relation, sequence, and boundary.
