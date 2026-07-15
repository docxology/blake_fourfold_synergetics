# Reassessment record — 14 July 2026

This record documents the second-pass review of the manuscript as a scholarly
argument, formal model, evidence system, and rendered publication. It is not a
claim that the project has exhausted Blake scholarship, Fuller studies, or the
public Quadray ecosystem.

## Research additions

The source audit verified the following public surfaces before they were added
to the ledgers:

- Luisa Calè, “William Blake’s ‘Fourfold Vision’,” a Modern Philology article
  whose institutional manuscript discusses Blake’s antiquarian training,
  shifting viewpoints, and reconstruction across partial appearances.
- The Buckminster Fuller Institute’s Synergetics overview, which situates the
  work as Fuller’s philosophical exploration, records its two-volume
  collaboration with E. J. Applewhite, and notes the difficulty of classifying
  its genre.
- Kirby Urner’s Quadray pages on introductory rays, XYZ conventions, the
  concentric hierarchy, volume, and Pascal’s tetrahedron.
- The Fuller Conjecture and the related Synergetics University articles already
  represented in `data/citation_ledger.yaml`, including the Open Letter,
  *Spelling Synergetics*, historical context, great circles,
  tension/integrity, and C60 essays.

The new Calè material is used to strengthen the Blake-side bridge to the atlas:
the relevant analogy is reconstruction across situated views, not the claim
that Blake had a tetrahedral coordinate system. The Fuller Institute material
is used as institutional context for why “philosophical system” is a live
description, not as independent proof of the Fuller Conjecture.

## Red-team findings and repairs

The first-pass project gates were useful but incomplete. Two false-certification
paths were found and repaired:

1. `ObservationFrame` accepted duplicate face indices because it validated set
   partitioning without validating tuple uniqueness or order. It now requires
   sorted, duplicate-free visible and latent face tuples.
2. `FourfoldAtlas` could declare all four faces observed even when its frames
   did not expose them. It now recomputes the union of frame-visible faces and
   rejects inconsistent declarations. Its `reconstructed_atlas_state` and
   atlas-level observability are explicit.
3. An empty custom camera sequence silently selected the default atlas because
   the builder used truthiness rather than `None` detection. Empty input now
   remains empty and incomplete.
4. Decimal floats were converted through binary floating-point residue despite
   the exact-rational contract. Decimal floats now pass through their printed
   decimal representation before becoming `Fraction` values.
5. The upstream analysis validator previously allowed absent public checkouts
   to pass if no mismatch was reported. It now fails closed when any pinned
   public checkout is unavailable or not at its declared commit.
6. Manuscript citations were checked against the BibTeX file but not against
   the citation ledger. The validator now rejects manuscript keys that are not
   ledgered.

These changes are accompanied by deterministic negative-control tests. They do
not prove the historical thesis; they make it harder for implementation errors
to masquerade as formal support.

## Extended upstream and scholarship audit

The extended pass checked the public repository surfaces against the currently
pinned commits and separated three kinds of upstream provenance that had
previously been too easy to conflate: repository code, software-release DOI,
and paper-level DOI. DataCite metadata resolves the observed drift as follows:

| Surface | Paper DOI selected for citation | Software DOI retained as companion | Previous identifier retained as history |
| --- | --- | --- | --- |
| QuadMath | `10.5281/zenodo.16887800` | `10.5281/zenodo.16887791` | `10.5281/zenodo.16887799` |
| Symergetics | `10.5281/zenodo.17114390` | `10.5281/zenodo.17114383` | `10.5281/zenodo.17114389` |

The project now stores this resolution in
`data/upstream_metadata_audit.yaml`, checks it against both the citation ledger
and the upstream manifest, and includes its checksum and canonical DOI map in
the provenance manifest. No DOI was silently replaced: the earlier records and
their observed repository locations remain visible in the audit.

The scholarly pass also tightened two interpretive risks. First, Calè’s
account of Blake’s practical-antiquary and changing-viewpoint work is now
treated as a stronger historical alternative to the tetrahedral analogy, not
as a decorative confirmation. Second, the technical visualization now declares
that the local rational basis has volume $8/3$, while Symergetics’ IVM unit
tetrahedron has normalized volume $1$; ratios and visibility are portable only
under an explicit scale law. The manuscript consequently distinguishes
coordinate-family continuity from numerical identity.

## Remaining limits

The project still has three declared limits:

- The private Fuller repository is represented by section identifiers, hashes,
  byte sizes, and aggregates only. Its arguments are not publicly inferred
  from metadata.
- The atlas is an orthographic face classifier, not a model of human vision,
  occlusion perception, or Blake’s physiological aesthetics.
- The golden thread is a selected traversal through the graph. Its readability
  is a publication decision, not evidence that Fuller’s system has one unique
  linear order.
- The local viewer is checked against QuadCraft’s selected browser surface but
  is not a copied implementation; its adapter boundary is intentionally
  declared as a reference comparison.

## Verification status

The reassessment adds the related-scholarship citation cluster, typed claims, a DOI
metadata audit, a scale-convention qualification, and the deterministic
camera-space diagnostic. The project must be
regenerated and rendered after this record is changed; the release handoff
should report the final test count, coverage, PDF dimensions, figure registry,
and provenance checksum rather than relying on this document alone.

## Attribution and abstract correction — 15 July 2026

A focused RedTeam pass found that the citation and BibTeX validators checked the
Fuller Conjecture URL and key but did not check its authorship or publication
date. The anchor is now recorded consistently as *The Fuller Conjecture*, by
Synergetics University, published 14 July 2026; the validator rejects a
misattributed anchor in the citation ledger, Synergetics University ledger, or
BibTeX entry. The abstract is now one citation-free paragraph that states the
Conjecture verbatim, identifies its source, gives the one/two/three-face formal
result, and names the paper’s contribution without presenting the paper as a
solution to Fuller’s entire system.
