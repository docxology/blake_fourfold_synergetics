# The Tetrahedral Atlas: Quadray, Partiality, and Fourfold Form {#sec:geometry}

## Four Faces, Four Aspects, One Qualified Analogy

The tetrahedron is the smallest regular polyhedron with four faces and four
vertices. In the implementation, the four vertices are the four Quadray basis
vectors; the four *faces* are indexed opposite those vertices. The distinction
between basis directions and faces matters: the paper’s “four aspects” are not
four independently observed objects. A camera observes a subset of faces
according to outward face normals; the remaining faces are latent for that
frame. This makes the analogy operational without pretending that a metaphor
is already a measurement.

The four-channel interpretive mapping is stored in
`data/mappings/fourfold_channels.yaml`. Its labels are Vision, Imagination,
Relation, and Totality. They are deliberately not hard-coded into the geometry
class. The geometry knows four indexed faces; the evidence layer records why a
particular Blake or Fuller concept has been associated with a channel.

## Four Rays, One Cartesian Space

Let $\mathbf{b}_1,\ldots,\mathbf{b}_4$ be the tetrahedral basis. A Quadray
point is represented as:

$$
\mathbf{x} = \sum_{i=1}^{4} q_i \mathbf{b}_i.
$$ {#eq:quadray_embedding}

Because the four basis vectors sum to zero, adding a common scalar to all
components leaves the Cartesian point unchanged. The implementation therefore
normalizes by subtracting the minimum component while retaining exact rational
values. The normalization is a gauge choice for representation, not an
additional physical or semantic dimension. It is a computational restatement
of coordinate redundancy, not a claim about the semantic meaning of Blake’s
fourfold vision.

The exact-volume implementation uses a determinant divided by six. The default
model has positive volume and four faces, and the test suite checks those
invariants directly. The mathematical and computational precedents are
documented by QuadMath and Symergetics [@quadmath2025; @symergetics2025]. These
invariants establish that the model is internally coherent; they do not
establish that tetrahedral geometry is Blake’s intended ontology.

## Units First: Why $8/3$ Is Not $1$

The project’s local basis is deliberately simple rather than silently
interchangeable with every upstream unit convention. Its four vectors are the
even-parity sign combinations of unit Cartesian components, so the default
Cartesian tetrahedron has exact volume $8/3$. Urner’s Quadray discussions emphasize that
scale and orientation must be declared when converting to XYZ
[@urner1997xyz]. Symergetics instead reports normalized Isotropic Vector Matrix
(IVM) volumes in which a unit tetrahedron is $1$, an octahedron is $4$, and a
cuboctahedron is $20$ [@symergetics2025]. QuadCraft’s browser conventions also
introduce their own normalization constants [@quadcraft2026].

These are compatible coordinate *families*, not identical numerical units. If
all vertices are rescaled by $s$, face visibility is unchanged while volume
scales as $s^3$:

$$
V(sM)=s^3V(M),\qquad V(M)>0.
$$ {#eq:scale_law}

Accordingly, this paper uses the local rational basis for exact round-trip and
observability tests, and quotes upstream IVM values only in their declared
normalized units. The bridge is invariant structure plus an audited conversion
boundary, not an assertion that $8/3$ and $1$ are the same volume. This small
distinction is essential: without it, numerical agreement could be produced by
unit drift rather than by a genuine invariant.

![FORMAL — Declared coordinate and volume conventions across the local exact model, Symergetics, and the QuadCraft browser reference. The table makes the scale boundary visible before any ratio or identity is compared.](../output/figures/coordinate_conventions.png){#fig:coordinate_conventions width=94%}

## The Cardinality of a View: One, Two, or Three

For a camera at position $\mathbf{c}$, a face is visible when its outward normal
has positive dot product with the direction from the face centroid to
$\mathbf{c}$. The admissible domain is the strictly exterior region of the
tetrahedron: interior points, the centroid, and points on the closed hull are
rejected by `TetrahedronModel.is_exterior_camera`. Each accepted frame is
therefore partial. Four deterministic camera positions produce the atlas in
[@fig:observation_atlas]. The maximum number of visible faces in a frame is
{{MAX_VISIBLE_FACES}}, while the atlas contains all {{ATLAS_OBSERVED_FACES}}
faces.

The strict inequality is intentional. A camera lying exactly on a face’s
supporting plane produces a tangent or degenerate boundary case; that face is
not counted as visible in this discrete model. A camera at the tetrahedron’s
center is rejected because it does not define an oriented observation. These
choices are formal conventions for a reproducible classifier, not claims about
the phenomenology of human sight.

Let $F=\{0,1,2,3\}$ be the indexed face set, $\mathbf{g}_f$ the centroid of
face $f$, and $\mathbf{n}_f$ its outward unit normal. For a camera position
$\mathbf{c}$, the visible and latent sets are defined by:

$$
V(\mathbf{c})=\{f\in F:\mathbf{n}_f\cdot(\mathbf{c}-\mathbf{g}_f)>0\},\qquad
L(\mathbf{c})=F\setminus V(\mathbf{c}).
$$ {#eq:visibility_rule}

For an exterior camera of a convex tetrahedron, the cardinality proposition used
by the project is:

$$
1\leq |V(\mathbf{c})|\leq 3,\qquad \mathbf{c}\in\operatorname{Ext}(M).
$$ {#eq:visibility_cardinality}

The three canonical fixtures make the bound constructive. A face-on camera
placed along one face normal exposes exactly one face; a camera oriented toward
an edge exposes exactly two; and a camera directed toward a vertex exposes
exactly three. A fourth exposed face is not a frame-level possibility in this
model. The sequence is shown in [@fig:visibility_cardinality]. It matters that
the one-face case is included: looking straight at one face is not an error or
an exception, but the minimal valid exterior observation.

## The Cardinality Proposition: A Proof by Face-Plane Dependence

The result does not depend on the regularity of the default model. Let $M$ be
any non-degenerate tetrahedron, let $A_f>0$ be the area of face $f$, let
$\mathbf{n}_f$ be its outward unit normal, and let
$h_f=\mathbf{n}_f\cdot\mathbf{g}_f$ be the oriented face-plane constant. Define
$d_f(\mathbf{c})=\mathbf{n}_f\cdot\mathbf{c}-h_f$. The convex half-space
description gives the closed tetrahedron as $d_f(\mathbf{c})\leq 0$ for every
$f$. Thus a strict exterior point has at least one positive $d_f$: if all four
were non-positive, the point would lie in the closed hull. The implementation
rejects the hull boundary itself, and treats a zero distance as tangent/latent
rather than visible.

The four outward face normals satisfy the area-weighted dependence

$$
\sum_{f=0}^{3} A_f\mathbf{n}_f=\mathbf{0}.
$$

This is the closed-surface flux identity for a constant vector field, and it
is also the force-balance identity of a polyhedron. Applying the divergence
theorem to the position field gives

$$
\sum_{f=0}^{3} A_fh_f
=\sum_f A_f\mathbf{n}_f\cdot\mathbf{g}_f
=3\operatorname{Vol}(M)>0.
$$

Consequently, for every camera position,

$$
\sum_f A_fd_f(\mathbf{c})
=\mathbf{c}\cdot\sum_fA_f\mathbf{n}_f-\sum_fA_fh_f
=-(3\operatorname{Vol}(M))<0.
$$

Because every $A_f$ is positive, all four distances cannot be positive. An
exterior camera has at least one positive distance, while the weighted identity
forbids four. Therefore

$$
1\leq |V(\mathbf{c})|\leq 3.
$$

This is the general proposition behind the classifier, not an empirical claim
about the 720-direction sample. Translation leaves the distances invariant,
uniform scaling multiplies them by a positive scalar, and reflection changes
the orientation bookkeeping but not the cardinality. The tests exercise these
families as well as the canonical model. A camera at the centroid or anywhere
strictly inside has no positive distance and is rejected; a camera on the hull
has all distances non-positive with at least one zero and is rejected; a remote
camera is accepted; an exterior tangent to a non-hull face plane is accepted,
but the zero-distance face remains latent under the strict visibility rule.

For an atlas $A=\{\mathbf{c}_1,\ldots,\mathbf{c}_m\}$, completeness is a
coverage condition, not a claim of four-face visibility in any one frame:

$$
\bigcup_{i=1}^{m}V(\mathbf{c}_i)=F,\qquad
1\leq |V(\mathbf{c}_i)|\leq 3\quad\text{for every accepted }i.
$$ {#eq:atlas_coverage}

![FORMAL — Formal tetrahedral model: four indexed faces, with color used as a computational identifier rather than a Blakean category. The model preserves the distinction between a four-part state and any single perspective on it.](../output/figures/fourfold_tetrahedron.png){#fig:fourfold_tetrahedron width=78%}

![FORMAL — Four deterministic orthographic projection frames. Saturated faces are classified as visible and pale faces are latent in each selected frame; the coordinated union, rather than any one view, covers all four faces.](../output/figures/observation_atlas.png){#fig:observation_atlas width=92%}

![FORMAL — Canonical visibility sequence for the formal exterior classifier: face-on = one visible face, edge-oriented = two, and vertex-oriented = three. Four-face coverage is reserved for the atlas-level union.](../output/figures/visibility_cardinality_sequence.png){#fig:visibility_cardinality width=98%}

The atlas is the crucial qualification. It does not make every face visible at
once. It preserves the object across coordinated observations, much as a
systematic account can preserve relations that no single proposition contains.
That is the precise sense in which the project uses “seeing all four sides.”
The phrase refers to an atlas, invariant representation, or synchronous model;
it never labels a single camera frame as four-face visibility.

The visibility matrix makes the negative control explicit: `1` means visible
in a particular frame and `0` means latent. The column-wise union is complete,
but no row is allowed to become a four-face perspective. The companion channel
figure shows the project’s four interpretive labels—Vision, Imagination,
Relation, and Totality—without collapsing them into the face indices.

![FORMAL — Binary visibility matrix for the formal observability rule: rows are camera frames, columns are indexed faces, and the column-wise union is the atlas coverage state. A row of four visible faces is intentionally absent as a negative control.](../output/figures/visibility_matrix.png){#fig:visibility_matrix width=88%}

## Sampling the Exterior: A Diagnostic, Not a Psychology

The atlas is a constructive existence result: these selected frames cover all
four faces. It does not by itself describe the distribution of face counts over
directions. To make that distinction measurable, the build samples 720
midpoints of a deterministic Fibonacci sphere and places the camera on a remote
exterior sphere. If $k_i=|V(\mathbf{c}_i)|$, the diagnostic reports:

$$
\bar{k}=\frac{1}{N}\sum_{i=1}^{N}k_i,
\qquad
\bar{o}=\frac{\bar{k}}{4},
\qquad N={{VISIBILITY_SAMPLES}}.
$$ {#eq:visibility_statistic}

The current run reports a mean of {{MEAN_VISIBLE_FACES}} visible faces and a
mean observability of {{MEAN_OBSERVABILITY}}; its complete count distribution
is `{{VISIBLE_FACE_DISTRIBUTION}}` (key = visible-face count, value = sampled
directions). This is a formal classifier diagnostic. It is not a model of human
vision, a psychophysical estimate, or a claim that any face count has a natural
probability in Blake’s poetry. The remote-camera choice removes the otherwise
confounding case in which a camera sphere intersects the tetrahedron itself.

![FORMAL — Deterministic camera-space diagnostic over 720 remote Fibonacci-sphere directions. One, two, and three visible faces occur; zero and four are absent. The finite sample describes the classifier, not human visual probability.](../output/figures/visibility_statistics.png){#fig:visibility_statistics width=88%}

![INTERPRETIVE — Project-level interpretive channels—Vision, Imagination, Relation, and Totality—mapped to formal indices while remaining separate from the tetrahedral implementation and from any historical claim that Blake used a coordinate system.](../output/figures/fourfold_channels.png){#fig:fourfold_channels width=92%}
