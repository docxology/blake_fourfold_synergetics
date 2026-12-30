# Testing and verification contracts

The acceptance target is at least 90% line coverage with no mocks. Coverage is
a floor, not the definition of correctness. The project combines unit,
integration, publication, and release-boundary checks.

| Contract | Primary implementation | Test surface |
| --- | --- | --- |
| exact-compatible coordinates | `geometry.py` | `test_geometry.py` |
| typed state and partial frames | `models.py` | `test_models.py` |
| one/two/three-face exterior visibility | `geometry.py` + `models.py` + `statistics.py` | `test_geometry.py`, `test_models.py`, `test_statistics.py` |
| deterministic figure registry | `figures.py` | `test_figures_and_viewer.py` |
| source-backed golden thread | `argument_graph.py` | `test_argument_graph.py` |
| golden-string traversal figure and graph/path distinction | `argument_graph.py`, `figures.py` | `test_argument_graph.py`, `test_figures_and_viewer.py` |
| citations, DOI audit, and rights | `evidence.py` | `test_evidence.py`, `test_publication_contracts.py` |
| Fuller Conjecture source authorship/date | `evidence.py` | `test_evidence.py`, `test_publication_contracts.py` |
| article ledger and title map | `evidence.py` | `test_evidence.py`, `test_publication_contracts.py`, `test_manuscript.py` |
| cover, ORCID, and DOI state | `config.yaml` + `cover_manifest.yaml` | `test_evidence.py`, template PDF QA |
| public upstream adapter execution | `upstream_analysis.py` | `test_upstreams.py` |
| token and bibliography resolution | `manuscript_variables.py` | `test_manuscript.py` |
| end-to-end project command | `cli.py` | `test_cli.py` |
| clean pinned upstream surfaces | `upstreams.py`, `upstream_analysis.py` | `test_upstreams.py` |
| locators, anchor baseline, public allowlist | `evidence.py`, `release.py` | `test_evidence.py` |
| synthetic caption, PDF image and preview-only HTML | `release.py`, `figures.py` | `test_rendered_release.py` with Poppler |
| Node/Python viewer parity | `viewer_model.py` | `test_figures_and_viewer.py` |

The manuscript-source contract also checks that runtime-derived prose is
hydrated before publication. In particular, the warrant taxonomy is generated
from `EpistemicStatus`, the graph path and transition count come from
`argument_graph.yaml`, and visibility sample/cardinality values come from the
formal model and statistics module. This prevents a changed five-item list or
camera diagnostic from silently leaving stale prose behind.

The camera-space statistic is tested for deterministic direction generation,
unit-vector quality, complete count accounting, and a zero-four-face negative
control. Its status is `formal_diagnostic_only`; no test interprets it as a
psychophysical result. The canonical visibility fixtures separately test a
straight-on one-face camera, a two-face edge view, a three-face vertex view,
interior-camera rejection, custom translated tetrahedra, and atlas-level
four-face reconstruction.

Check the tracked edition’s DOI metadata separately using the
[provenance guide](provenance.md). The public synthetic preview title page
should show its fixture label, cover image, and ORCID. Its staged publication
metadata omits the edition DOI and suggested citation. Figure registry metadata must
include an epistemic label, claim IDs, source scope, rights status, alt text,
and—where relevant—the camera domain and allowed cardinalities.

Stage a fresh public checkout with the [pinned build guide](reproducibility.md#stage-the-project).
To repeat the native suite from that checkout:

```bash
uv run --locked pytest tests/ --cov=src/fourfold_vision --cov-report=term-missing --cov-fail-under=90
uv run --locked python scripts/validate_project.py
```

The formal proposition is tested against arbitrary translated, uniformly
scaled, reflected/skew rational tetrahedra and both orthographic and pinhole
projections. Negative controls include forged interior frames, hull cameras,
four-face frame attempts, empty/incomplete atlases, stale statistics, invalid
PNG payloads, dirty checkouts, modified selected upstream files, missing
locators, deleted anchors, and private payloads in a public selection.
