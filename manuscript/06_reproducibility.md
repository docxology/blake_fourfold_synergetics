# Reproducibility: From Pinned Surfaces to a Public Artifact {#sec:reproducibility}

The project contains {{CITATION_COUNT}} ledger entries and a golden thread of
{{GOLDEN_THREAD_NODES}} nodes. Its fonds register contains {{LOCAL_FONDS}}
available local records, while the private Fuller manifest contributes
{{FULLER_PRIVATE_SECTIONS}} metadata-only section records. The current build
reports {{UPSTREAM_PIN_MISMATCHES}} upstream pin mismatches and
{{PRIVATE_METADATA_MATCHES}} private metadata hash matches
({{PRIVATE_METADATA_STATUS}}). The source tree is organized so that pure
geometry can be tested without network access, figures can be regenerated from
the local data manifests, and upstream revisions can be checked separately.

The cover is handled as a versioned editorial asset rather than as evidence.
`data/cover_manifest.yaml` records its checksum, alt text, generated-art
status, and private-first release posture; the build copies the checked asset
from `assets/` into `output/figures/`. This keeps the publication visually
coherent without allowing generated imagery to acquire the authority of a
primary Blake or Fuller source.

The reproducibility sequence is:

1. validate ledgers and verify pinned public checkouts;
2. run upstream/fonds analysis and persist checksums;
3. hydrate tokens and run exact geometry/observability tests;
4. generate figures and the dependency-free browser viewer;
5. render and validate the manuscript through `docxology/template`.

The canonical local sequence is:

```bash
uv run python scripts/sync_upstreams.py
uv run python scripts/build_upstream_analysis.py
uv run python scripts/z_generate_manuscript_variables.py
uv run python scripts/build_figures.py
uv run python scripts/build_viewer.py
```

The upstream manifest pins public repositories by commit and records the
private Fuller corpus separately. The provenance manifest is deterministic and
contains source identities and citation keys, not raw private payloads. Public
release packaging must pass the rights gate before it can include any data
artifact beyond code, metadata, aggregate diagnostics, or generated geometry.

Tests enforce the key negative control: an atlas may cover
{{FACE_COUNT}} faces, but no camera frame may expose all {{FACE_COUNT}}. They also require generated
token values and reject unresolved placeholders. The architecture follows the
`template/` precedent [@reproducibleresearch2026] and treats manuscript
generation as a stateful decision surface [@markdowndecisionprocess2025].
