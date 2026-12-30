# Provenance and upstream policy

`data/upstream_manifest.yaml` pins the public Blake, QuadMath, Symergetics, and
QuadCraft revisions by commit. It also records the private Synergetics revision
and marks its selected surface as private. `data/citation_ledger.yaml` is the
claim-facing bibliography inventory; `docs/manuscript/references.bib` is its Pandoc
rendering counterpart; `data/claim_ledger.yaml` is the typed claim surface
linking statements to citations, epistemic status, and rights posture.

`data/upstream_surface_manifest.yaml` narrows each repository to the source
paths and symbols actually used by this project. The generated
`output/data/upstream_analysis.json` records SHA-256 checksums for those files,
the Blake target-ledger version and counts, executed QuadMath and Symergetics
results, the QuadCraft identity-suite outcome, local HEAD/pin comparisons, and
selected-symbol availability. This makes the adapter boundary inspectable
without importing a complete upstream engine into the project.

Version 0.3 also records checkout cleanliness and SHA-256 content hashes for
the selected files as read from the pinned Git tree. A matching `HEAD` with a
dirty worktree, untracked payload, submodule, or edited selected file fails the
verification gate. The private Fuller section command is deliberately separate
and requires an authorized checkout; public CI never acquires it.

`data/synergetics_university_ledger.yaml` adds article-level reception roles,
manuscript reach, claim IDs, and quote/argument locators; *The Fuller
Conjecture* is the anchor, credited to Synergetics University and dated 14 July
2026, and its canonical Substack URL is tested. `data/title_map.yaml`
controls the revised manuscript headings without changing explicit anchors.
`data/locator_ledger.yaml` records source role, stable locator, quote locator,
retrieval checksum, rights status, claim IDs, and manuscript reach. Its
`verified` state is stronger than HTTP reachability. `data/anchor_baseline.yaml`
records the prior explicit anchors and fails if one disappears.

DOI identity is a separate provenance layer. `data/upstream_metadata_audit.yaml`
records the manuscript-facing paper DOI, the companion software-release DOI,
the earlier version identifier where present, the repository locations in which
each was observed, and the resolution basis. The validator requires the
canonical DOI to agree with both `data/upstream_manifest.yaml` and the citation
ledger. A paper citation therefore does not silently stand in for a code
release, and a repository README does not silently override a versioned paper
record.

The scholarly provenance is intentionally layered. Donald Ault, Amy Edmondson,
Keith Davies, Luisa Calè, David Groves, and David Erdman are used as identified
scholarly controls for Blake/Newton, Fullerian geometry, changing viewpoints,
fourfold vocabulary, and the critical edition. Kirby Urner’s public
Quadray essays are cited as a technical/pedagogical lineage for tetrahedral
coordinates, relational shape records, volume, and combinatorial paths. The
Synergetics University Substack cluster is cited as contemporary interpretive
scholarship: *The Fuller Conjecture* supplies the central exposition problem;
the *Spelling Synergetics* essays supply figure/ground and media-ecology
bridges; and the historical-context, great-circles, tension/integrity, C60,
and Open Letter essays supply bounded contextual comparisons. These sources
are recorded in `data/citation_ledger.yaml` and `data/claim_ledger.yaml`, but
their interpretations are never silently promoted to Blake or Fuller primary
evidence.

`data/cover_manifest.yaml` applies the same discipline to the generated cover:
it records the image checksum, alt text, generator, and private-first release
posture. The validator confirms that the versioned source asset and generated
output copy are identical. The cover is editorial compression, never evidence
for a historical or mathematical claim.

The cover workflow uses the retained BeCreative-generated composition as the
canonical graphical abstract. `paper.cover.image` points to the generated
output so the template title page displays it; the Markdown image remains a
source-readable duplicate. The [archived manuscript configuration](releases/v0.3.0/manuscript-config.yaml)
and [archived citation](releases/v0.3.0/CITATION.cff) retain the minted DOIs for the historical
0.3.0 edition. The version DOI is `10.5281/zenodo.21388457`, and the concept DOI is
`10.5281/zenodo.21388456`. A tracked configuration with `publication.doi_status`
set to `forthcoming` must use an empty `publication.doi`. The validator
also requires a nonempty `publication.doi_migration` note. The note describes
the migration procedure, while `publication.doi_status` records the edition's
current status.

The preferred citation in [CITATION.cff](../CITATION.cff) points to this
edition. The development version identifies the code and the synthetic
fixture preview, whose title states its scope. Its generated
configuration omits the publication DOI, concept DOI, DOI status, and suggested
edition citation. The tracked metadata remains the citation source for the
historical edition. The ORCID is bare in YAML for the renderer and canonicalized
as a URL in `CITATION.cff`.

The implementation does not vendor complete upstream repositories. A future
adapter may acquire a pinned revision locally, but generated output must retain
the exact pin and checksum. The QuadCraft viewer is an independent reference
implementation checked against the selected browser surface, not a claim that
the full engine has been imported. The private repository is never copied into
the public template checkout or a public release package. The Fuller section
manifest retains only section IDs, blob hashes, and byte sizes; the analysis
report never reads private section text.

The public selection is separately defined by the
[release allowlist](../data/public_release_allowlist.yaml). Its manifest records
allowed-file checksums and explicit exclusions. A clean public checkout selects
the [tracked synthetic section manifest](../data/fuller_section_manifest.synthetic.yaml).
An authorized local metadata manifest takes precedence when present. The
[synthetic preview](reproducibility.md#evidence-and-release-scope) and the
owner-bound build each have evidence separate from the public export audit.
