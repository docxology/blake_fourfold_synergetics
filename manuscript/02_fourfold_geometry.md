# Four-fold vision and tetrahedral geometry {#sec:geometry}

## A qualified analogy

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

## Quadray coordinates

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

## Unit conventions and scale discipline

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

![Declared coordinate and volume conventions across the local exact model, Symergetics, and the QuadCraft browser reference. The table makes the scale boundary visible before any ratio or identity is compared.](../output/figures/coordinate_conventions.png){#fig:coordinate_conventions width=94%}

## Partial view and total atlas

For a camera at position $\mathbf{c}$, a face is visible when its outward normal
has positive dot product with the direction from the face centroid to
$\mathbf{c}$. Each frame is therefore a partial observation. Four deterministic
camera positions produce the atlas in [@fig:observation_atlas]. The maximum
number of visible faces in a frame is {{MAX_VISIBLE_FACES}}, while the atlas
contains all {{ATLAS_OBSERVED_FACES}} faces.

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

For an atlas $A=\{\mathbf{c}_1,\ldots,\mathbf{c}_m\}$, completeness is a
coverage condition, not a claim of four-face visibility in any one frame:

$$
\bigcup_{i=1}^{m}V(\mathbf{c}_i)=F,\qquad
\max_i|V(\mathbf{c}_i)|\leq 3.
$$ {#eq:atlas_coverage}

![Formal tetrahedral model: four indexed faces, with color used as a computational identifier rather than a Blakean category. The model preserves the distinction between a four-part state and any single perspective on it.](../output/figures/fourfold_tetrahedron.png){#fig:fourfold_tetrahedron width=78%}

![Four deterministic orthographic camera frames. Saturated faces are classified as visible and pale faces are latent in each selected frame; the coordinated union, rather than any one view, covers all four faces.](../output/figures/observation_atlas.png){#fig:observation_atlas width=92%}

The atlas is the crucial qualification. It does not make every face visible at
once. It preserves the object across coordinated observations, much as a
systematic account can preserve relations that no single proposition contains.
That is the precise sense in which the project uses “seeing all four sides.”

The visibility matrix makes the negative control explicit: `1` means visible
in a particular frame and `0` means latent. The column-wise union is complete,
but no row is allowed to become a four-face perspective. The companion channel
figure shows the project’s four interpretive labels—Vision, Imagination,
Relation, and Totality—without collapsing them into the face indices.

![Binary visibility matrix for the formal observability rule: rows are camera frames, columns are indexed faces, and the column-wise union is the atlas coverage state. A row of four visible faces is intentionally absent as a negative control.](../output/figures/visibility_matrix.png){#fig:visibility_matrix width=88%}

## A finite camera-space statistic

The atlas is a constructive existence result: these selected frames cover all
four faces. It does not by itself describe the distribution of face counts over
directions. To make that distinction measurable, the build samples 720
midpoints of a deterministic Fibonacci sphere and places the camera on a remote
exterior sphere. If $k_i=|V(mathbf{c}_i)|$, the diagnostic reports:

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

![Deterministic camera-space diagnostic over 720 remote Fibonacci-sphere directions. One, two, and three visible faces occur; zero and four are absent. The finite sample describes the classifier, not human visual probability.](../output/figures/visibility_statistics.png){#fig:visibility_statistics width=88%}

![Project-level interpretive channels—Vision, Imagination, Relation, and Totality—mapped to formal indices while remaining separate from the tetrahedral implementation and from any historical claim that Blake used a coordinate system.](../output/figures/fourfold_channels.png){#fig:fourfold_channels width=92%}
