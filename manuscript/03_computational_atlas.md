# The Executable Atlas: Geometry, Evidence, and the Golden Thread {#sec:computational_atlas}

## Pinned Surfaces and Local Adapters

The project has a layered architecture. `geometry.py` contains pure exact/rational
geometry and float projection. `models.py` defines the public data contracts.
`evidence.py` validates citations, rights, and upstream pins. The figure and
viewer modules are renderers over those contracts, not alternate sources of
mathematical truth. `statistics.py` adds a deterministic camera-space
diagnostic; it reports face-count frequencies while preserving the boundary
between formal classifier behavior and claims about human perception.

The public upstreams are pinned rather than vendored. `docxology/blake` offers
the corpus contract and rights-aware release surfaces
[@blakecorpus2026]. The viewer is an independent small implementation checked
against QuadCraft’s browser projection precedents [@quadcraft2026], while the
exact arithmetic remains local and auditable against the QuadMath and
Symergetics precedents. This wording matters: no upstream engine is silently
repackaged as if it were project-native code.

The build now exercises those surfaces. The Blake adapter parses the
canonical target ledger at version `2026-06-22`: {{BLAKE_TARGETS}} target
records in {{BLAKE_CATEGORIES}} categories. The QuadMath adapter imports the
real `Quadray`, determinant-volume, Cartesian round-trip, and
`fisher_information_quadray` surfaces, exposing {{QUADMATH_API_SURFACE}}
selected symbols in the analysis report [@quadmath2025]. The Symergetics
adapter instantiates its unit tetrahedron, octahedron, and cuboctahedron and
records the executed ratio {{SYNERGETICS_VOLUME_RATIO}} [@symergetics2025].
Finally, a Node subprocess runs QuadCraft’s {{QUADCRAFT_CHECKS}}-check geometric identity
suite; the selected surface reports {{QUADCRAFT_CHECKS}} checks before the
browser viewer uses the related projection module [@quadcraft2026]. The
analysis records {{SURFACE_CHECKSUMS}} selected-file checksums and reports
{{MISSING_SURFACE_SYMBOLS}} missing selected symbols, so a passing geometry
figure cannot conceal a changed adapter surface.

## A Verification Gate Before Interpretation

The generated invariant figure reports the checks that must pass before the
interpretive figures are trusted: {{QUADRAY_BASIS_COUNT}} basis vertices,
{{FACE_COUNT}} faces, positive volume, exactly {{VALID_FRAME_CARDINALITIES}}
faces exposed in every accepted orthographic camera frame, and {{ATLAS_OBSERVED_FACES}}
faces covered by the atlas. The results are shown in
[@fig:quadray_invariants].

![FORMAL — Computational gate for the formal bridge: tetrahedral structure, exact volume, Quadray/Cartesian round-trip normalization, atlas coverage, and the partial-view negative control. These checks certify the implementation, not a Blakean ontology.](../output/figures/quadray_invariants.png){#fig:quadray_invariants width=88%}

The browser viewer makes the same distinction interactively. It exposes camera
azimuth and elevation, highlights visible faces, labels latent faces, and
provides face-on/edge-oriented/vertex-oriented presets for cardinalities
{{VALID_FRAME_CARDINALITIES_AND}}. It is an interface for inspecting the model, not a replacement for the
reproducible static figures. The viewer uses the same {{QUADRAY_BASIS_COUNT}} basis vertices and
face ordering as the Python implementation.

The static atlas and the viewer have complementary epistemic roles. The static
figures are versioned publication artifacts with captions and registry metadata;
the viewer is a navigable instrument for exploring camera state. Neither surface
is allowed to imply that rotating a model produces simultaneous optical access
to {{FACE_COUNT}} faces. The generated JSON statistic makes the same restriction
machine-readable for downstream audits.

## A Readable Path Through a Radiating Graph

The argument graph is a second atlas. Its nodes are claims or transitions and
its edges record relations such as comparative response, formal analogy,
computational test, integration, and qualification. The golden thread selects
one path: the presentation problem leads to Blake’s fourfold critique, then to
the tetrahedral grammar, the partial-observation atlas, the philosophical-system
claim, and finally the historical limitation.

![INTERPRETIVE — The selected golden-thread path is a readable traversal through a larger source-backed argument graph. Radiating alternatives, formal tests, tensions, and qualifications remain in the graph even when the manuscript presents one ordered route.](../output/figures/golden_thread_graph.png){#fig:golden_thread width=95%}

This graph structure formalizes the Fuller Conjecture’s presentational problem.
The path is sequential because a reader needs an order; the graph remains
non-linear because the meaning of each node depends on reciprocal relations.
The software can therefore expose the line without claiming that the line is
the whole system. This graph/path distinction follows the language-decomposition
and handshake intuition of *Graphspeak* [@graphspeak2025].
