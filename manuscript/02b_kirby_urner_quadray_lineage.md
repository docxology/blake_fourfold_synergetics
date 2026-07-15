# Kirby Urner’s Quadray Lineage: Computation as Synergetic Pedagogy {#sec:urner}

## From Four Rays to a Computable Language

Kirby Urner’s Quadray essays provide an important technical and pedagogical
lineage for this project. They are not peer-reviewed historical scholarship on
Blake, and they should not be treated as Fuller’s own unmediated voice. They
are, however, primary records of an early effort to make Synergetics executable
and teachable on the web. Urner’s introduction begins with a sentence that
could serve as a compact prehistory of the present viewer: “The game of
quadrays starts with a regular tetrahedron and four rays pointing from its
center to the four corners” [@urner1997intro].

That sentence changes the status of the tetrahedron. It is not merely an
illustration placed beside a theory; it is a construction interface. A learner
can start with four directions, combine them, and ask what spatial relations
follow. This is close to the present paper’s operational move: fourfold vision
is not assigned four meanings by fiat, but modeled as a state whose aspects,
views, and relations can be inspected.

## Coordinate Systems Are Choices, Not Revelations

Urner’s *Quadrays and XYZ* is especially useful because it refuses to hide the
choices that make a coordinate system usable. The relation between Quadray and
Cartesian coordinates requires declared conventions of scale and orientation
[@urner1997xyz]. This is the right scholarly posture for the Blake comparison.
The tetrahedron does not reveal Blake’s meaning by itself; it supplies a
convention under which partiality, visibility, and reconstruction can be
calculated.

The present implementation makes the same convention explicit in a slightly
different way. Its four basis vectors sum to zero, so adding a common scalar to
all four coordinates leaves the Cartesian point unchanged. Subtracting the
minimum component chooses a normalized representative. Urner’s work helps
locate this operation historically as a practical coordinate problem; the
current code treats it as a declared gauge choice. Neither normalization nor
the four basis labels should be mistaken for an additional physical dimension
or a semantic partition of Blake.

This distinction also prevents a common form of technical mythology. A
coordinate system can be elegant, old, influential, or useful without being the
unique language of nature. In *Finding A Context for Synergetics*, Urner
distinguishes the overstrong claim that Fuller discovered nature’s geometry
from the more defensible claim that Fuller helped popularize a geometry nature
already uses [@urner2021context]. The same restraint governs this paper’s
historical claims.

## Shapes as Relations, Not Inventories

Urner’s *Quadrays and the Concentric Hierarchy* treats polyhedra as relational
data: points are stored as four-tuples and shapes as collections of edges
[@urner1997shapes]. This is a direct antecedent for the project’s separation of
models from renderers. A figure is not the object; it is one view generated from
an indexed object and a declared camera. The current `TetrahedronModel`,
`ObservationFrame`, and figure registry extend this principle into a
rights-aware publication pipeline.

The same essay is pedagogically important because it treats the tetrahedron,
dual tetrahedron, octahedron, and related forms as a connected family rather
than as isolated solids. Urner’s *Quadrays and Volume* then moves from edge
differences to volume calculation and links the coordinate representation to
the Synergetics concentric hierarchy [@urner1997volume]. *Pascal’s Tetrahedron*
extends the lineage toward combinatorial paths and integer-addressed motion
[@urner2000pascal]. These precedents sharpen the present distinction between
three layers:

1. a coordinate convention;
2. a relational object model; and
3. a rendered or traversed observation.

The visual atlas is consequently not a claim to have found the “true” view of a
tetrahedron. It is a controlled experiment in how several partial views can be
registered against one relational object.

## Three Lineages, No Historical Shortcut

Urner’s technical work clarifies how Fuller’s geometry can become a curriculum:
four rays become addresses, addresses become points, points become edges and
polyhedra, and polyhedra become computations. Fuller’s philosophical language
then supplies a larger vocabulary—Universe, interaccommodation, minimum
structural event—within which those computations can be interpreted. The
levels remain distinct. Urner’s pages are evidence for a technical lineage and
an educational practice; Fuller’s books are evidence for Fuller; Blake’s texts
are evidence for Blake.

The analogy to Blake enters at the level of perceptual organization. Blake’s
*Jerusalem* states: “If the Perceptive Organs vary, Objects of Perception seem
to vary: / If the Perceptive Organs close, their Objects seem to close also”
[@blake1794jerusalem]. Urner’s coordinate pedagogy does not prove this claim,
but it gives the paper a precise model of what “closure” can mean in one
restricted domain: a view is generated from a frame, and the frame determines
which faces are visible, latent, or reconstructed. The model makes the
relation inspectable without collapsing Blake’s theological and poetic
argument into geometry.

## What This Project Adds

This project therefore cites Urner as a formative technical interlocutor, not
as a token name in a bibliography. The adapter boundary preserves that
distinction: the project does not vendor Urner’s pages or claim to reproduce
his historical code; it reimplements a small, tested surface and records the
upstream QuadMath, Symergetics, and QuadCraft executions separately. The
result is a lineage with visible seams: Urner’s coordinate pedagogy, Fuller’s
Synergetic system, the public software surfaces, and the new interpretive
mapping each remain identifiable.
