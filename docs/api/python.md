# Python API

Import the names below from `fourfold_vision`. The package root defines
the [export list](../../src/fourfold_vision/__init__.py). The
[architecture guide](../architecture.md) explains how those interfaces fit
together.

## Geometry and visibility

| Exports | Contract |
| --- | --- |
| `BASIS`, `FACE_VERTICES`, `QuadrayPoint`, `TetrahedronModel` | Quadray basis and tetrahedral face indexing, a point representation, and the model passed to the projection routines. |
| `FourfoldState`, `ObservationFrame`, `FourfoldAtlas`, `InvariantReport` | Four-part state, a single projection, the union of projected face observations, and a report containing the geometry check results. |
| `project_tetrahedron`, `canonical_visibility_cases`, `build_fourfold_atlas` | Project the model from an exterior camera, construct the canonical one-, two-, and three-face cases, or build a collection of frames. `require_complete=True` requires an atlas whose frames collectively cover every face. |
| `compute_frame_observability`, `compute_observability`, `compute_atlas_coverage` | Compute a face fraction for one projection or across an atlas. `compute_observability` follows the single-frame contract. |
| `validate_observation_frame`, `verify_geometry_invariants` | Return frame diagnostics or a structured invariant report. |
| `DEFAULT_VISIBILITY_SAMPLES`, `VisibilityStatistics`, `fibonacci_camera_directions`, `compute_visibility_statistics` | Deterministic camera directions and distributions of visible face counts. The default sweep takes 720 samples. |
| `write_visibility_statistics`, `validate_visibility_statistics` | Write the statistics JSON or inspect a saved file for diagnostics. |

The [geometry](../../src/fourfold_vision/geometry.py) and
[statistics](../../src/fourfold_vision/statistics.py) modules implement
these contracts. Four-face coverage refers to an atlas. An accepted single
exterior frame shows at most three faces.

## Evidence and artifact checks

Validators in this table return diagnostic strings as a tuple. An empty
tuple means the check reported no violations for the supplied inputs. Supply
the appropriate ledger paths and citation or section sets where the signature
calls for them. Some input loading and parsing errors may propagate.

| Exports | Contract |
| --- | --- |
| `EvidenceClaim`, `EpistemicStatus`, `load_evidence_claims` | Load records with explicit warrant classes for a claim. |
| `ArgumentNode`, `ArgumentEdge`, `ArgumentGraph`, `ARGUMENT_GRAPH_OUTPUTS`, `build_argument_graph`, `load_argument_graph`, `validate_argument_graph`, `extract_golden_thread` | Construct, load, validate and traverse the argument graph. Supply citation keys to check its reference bindings. The extractor returns ordered nodes and raises `ValueError` for an invalid graph. |
| `validate_bibliography`, `validate_citation_ledger`, `validate_claim_ledger`, `validate_source_ledger`, `validate_fonds_manifest`, `validate_fuller_conjecture_metadata`, `validate_synergetics_university_ledger`, `validate_locator_ledger` | Check citation, claim and source records and their stated bindings to the manuscript. Historical inferences require their own source evidence. |
| `validate_anchor_baseline`, `validate_title_map`, `validate_publication_config`, `validate_cover_manifest`, `validate_figure_registry` | Check manuscript anchors and titles, render configuration, cover evidence, and the generated figure registry with its files. |
| `UpstreamPin`, `load_upstream_catalog`, `verify_local_checkout`, `validate_upstream_manifest`, `validate_surface_manifest`, `validate_upstream_metadata_audit` | Read pin descriptors, check local checkout identity and selected source paths, and validate the upstream declarations. `verify_local_checkout` returns a boolean. |
| `build_upstream_analysis`, `write_upstream_analysis`, `write_provenance_manifest` | Build the upstream report from local checkouts or write the analysis and provenance artifacts to disk. |
| `validate_private_section_manifest`, `verify_private_fuller_sections`, `validate_rights_gate`, `validate_public_release` | Check metadata and rights policy. Private section verification requires an authorized local checkout. The public release validator checks the export selection and writes the report by default, including diagnostics when the check fails. |

The individual interfaces are defined in
[evidence](../../src/fourfold_vision/evidence.py),
[argument graph](../../src/fourfold_vision/argument_graph.py),
[figures](../../src/fourfold_vision/figures.py),
[upstream pins](../../src/fourfold_vision/upstreams.py),
[upstream analysis](../../src/fourfold_vision/upstream_analysis.py), and
[release validation](../../src/fourfold_vision/release.py).

## Manuscript pipeline

Use the [project workflow](../reproducibility.md) to prepare public upstreams,
compute the analysis, hydrate the manuscript, and build figures and the
viewer. The upstream analyzer and hydrator share the project's staged analysis
and manuscript-variable artifacts. Figure generation uses the selected section
manifest and writes a registry that the project validator and Template render
consume. The public run uses the tracked synthetic section manifest.

The offline viewer builds a sibling JavaScript model with CommonJS exports
`vertices`, `faces`, `presets`, `visibleForAngles(azimuthDegrees,
elevationDegrees)`, `presetVisible(name)`, `atlasCoverage()` and
`contract`. The query functions return face indices. `presetVisible`
takes one of the documented `face-on`, `edge-oriented` or
`vertex-oriented` preset names. `atlasCoverage` returns the sorted
union across the model's four fixed exterior cameras.
[Viewer model implementation](../../src/fourfold_vision/viewer_model.py)
