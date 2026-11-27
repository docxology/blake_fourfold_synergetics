# Release and Method: Adapters, Interfaces, and the Ethics of Access {#sec:release}

## Adapters Instead of Vendored Engines

The project’s software architecture follows a private-first, public-safe
posture. Public repositories are acquired at pinned commits and narrowed by
`data/upstream_surface_manifest.yaml`. The analysis artifact records selected
source checksums, API symbols, and the results of small real executions. The
complete upstream repositories remain in an ignored cache; the project ships
the adapter logic, manifests, and reproducible commands.

This follows the infrastructure-as-code and provenance discipline developed in
the *template/* reproducible-research fond [@reproducibleresearch2026]. The
manuscript is also treated as a stateful document surface: source Markdown,
generated variables, resolved Markdown, figures, and rendered PDF are
successive states with validation gates, an approach consonant with the
Markdown Decision Process [@markdowndecisionprocess2025].

## The Visual Interface as a Research Instrument

QuadCraft’s JavaScript coordinate and projection logic is used as a declared
reference surface for a dependency-free browser viewer. The viewer’s small
implementation is tested independently; rotation, face highlighting, basis
overlays, and latent-face labels expose the distinction between visible and
reconstructed state. It is deliberately smaller than the C++ engine: its
purpose is to make the paper’s formal claim inspectable in a browser, not to
reproduce an entire game [@quadcraft2026]. The distinction between “reference
surface” and “copied implementation” is recorded in the upstream manifest and
keeps provenance honest.

The release surface also includes accessible color choices, explicit labels,
machine-readable figure metadata, and a static fallback for every interactive
view. This responds to the accessibility and open-learning concerns of the
Active Inference accessibility fond [@accessibilityactiveinference2025]. The
Generative Research Team precedent supplies a complementary model of modular
human, computational, and informational roles [@generativeresearchteams2023].

The cover follows the same separation of concerns. Its generated image carries
an explicit alt-text record and a checksum, while the title and subtitle remain
typeset in the manuscript. The image can therefore carry atmosphere and
conceptual compression without becoming a rasterized source citation or a
barrier to text extraction.

## What Public Means Here

Public-safe does not mean source-free. It means that the public artifact can
reconstruct the project’s code, pins, ledgers, generated geometry, and
aggregate diagnostics while directing readers to the authoritative source
repositories for material that is not redistributed. Rights status is carried
as data and checked as code.
