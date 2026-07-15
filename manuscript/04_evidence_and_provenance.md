# Fonds, Sources, and Warrants: A Rights-Aware Blake–Fuller Corpus {#sec:evidence}

## Seven Blake Studies, Seven Jobs in the Argument

The project treats previous work as a connected evidence network.
The matrix in [@fig:blake_evidence_matrix] records each paper’s substantive
role: comparison [@blakefuller2023], fourfold/tetrahedral vocabulary
[@mathartblake2024], predictive perception [@doorsperception2026], fourfold
hierarchy and pragmatic geometry [@beforepragmatism2026], closure
[@blakejiang2026], material valuation [@bimetalism2026], corpus and rights
discipline [@mappingblake2026], and the agent–niche relation
[@agentandniche2025]. The eighth Blake-related fond is therefore present in the
matrix and ledger rather than silently omitted.

## Warrants That Do Not Transfer

The paper’s central discipline is not simply “more citations.” It is a rule
about what each kind of evidence is allowed to warrant:

| Evidence layer | What it can support here | What it cannot support by itself |
| --- | --- | --- |
| Blake primary text or image | A claim about Blake’s wording, object, or historical textual situation | A Quadray theorem or Fuller’s later conceptual identity |
| Blake or Fuller scholarship | Editorial context, competing interpretations, and historiographic caution | A substitute for inspecting the primary object or a software execution |
| Formal mathematics | Coordinate identities, normalization, volume, and visibility invariants | Blakean meaning, historical influence, or philosophical truth |
| Executed software surface | A reproducible result at a pinned revision and selected API boundary | The correctness of an upstream’s entire repository or corpus |
| Private metadata and aggregates | Section identity, provenance, and release-safe corpus structure | The content or argument of an unexported private section |
| Interpretive mapping | A readable, inspectable analogy marked as a project construct | Evidence that the historical actors held the mapped concepts |

This hierarchy prevents a common category error: a formal diagram can clarify a
comparison without becoming evidence for the historical proposition that
motivated it. `claim_ledger.yaml` and the argument graph encode that boundary.

The Fuller argument is similarly stratified. The following table is the
paper’s anti-conflation control:

| Layer | Example | Warrant in this paper | Status |
| --- | --- | --- | --- |
| Fuller primary proposition | Fuller’s section-numbered claims about interaccommodation, tetrahedral coordination, and generalization in *Synergetics* | Historical reconstruction of Fuller’s vocabulary, checked against the cited edition | Primary, edition-limited |
| Fuller Conjecture interpretation | “there exists a line of reasoning…”; Kenner’s elusiveness of linearity; facts/rules; naturalism, structural realism, psychohistoricism | Contemporary reception source that frames the presentational problem | Anchor reception scholarship |
| Synergetics University reception | *Spelling Synergetics*, *Great Circles*, *Tension and Integrity*, C60, and the Open Letter | Article-level interpretive and material-afterlife context | Citation-only related scholarship |
| This paper’s formal construction | Visibility rule, cardinality proposition, exact Quadray round trip, atlas union, statistics fingerprint | Reproducible mathematical/software result | Formal/software |
| This paper’s analogy | Blakean fourfold language ↔ four indexed aspects preserved across partial views | Qualified structural interpretation, bounded by historical non-identity | Interpretive; no influence claim |

The table makes a deliberate asymmetry visible: the Fuller Conjecture can
motivate a presentation problem without becoming evidence for what Fuller
historically meant, and a successful geometric test can constrain the analogy
without proving it. The locator ledger records this distinction at source and
claim level.

![HISTORICAL — Blake portfolio evidence matrix: each prior work has a substantive role in the present argument, while primary texts, interpretive scholarship, software diagnostics, and release status remain distinct evidence layers.](../output/figures/blake_evidence_matrix.png){#fig:blake_evidence_matrix width=88%}

The public `blake` ledger and diagnostics support reproducible corpus claims
without granting permission to redistribute provider materials.

## The Fuller Corpus: Primary Text, Private Metadata, Public Limits

The private Synergetics repository contributes {{FULLER_PRIVATE_SECTIONS}} section identifiers,
blob hashes, byte sizes, figure provenance, and derived metadata aggregates.
It does not become a second publication channel for the private PDF or scraped
records. The visual shown in [@fig:fuller_section_aggregate] plots the
manifested byte sizes of those section records; it is intentionally a
metadata-derived aggregate rather than a transcription or facsimile of a
private source. The public boundary is tested by the rights matrix and the
private manifest’s explicit `metadata_only` release posture.

![RIGHTS — Rights-safe aggregate of private Fuller section identifiers: the plot uses manifest metadata such as byte size and section identity, contains no private text or raw figure payload, and therefore supports provenance rather than substantive quotation.](../output/figures/fuller_section_aggregate.png){#fig:fuller_section_aggregate width=90%}

## DOI Drift as Scholarly Evidence

The upstream audit found multiple families of identifiers in the QuadMath and
Symergetics surfaces. Each family contains a paper-level record and a
companion software-release record; in the remaining cases the paper-level record also
has a preceding version. Treating these as interchangeable would make the
paper appear more stable than its provenance actually is. The resolved policy
is therefore explicit:

| Upstream | Manuscript-facing paper record | Companion software record | Earlier/observed record retained in audit |
| --- | --- | --- | --- |
| QuadMath | `10.5281/zenodo.16887800` | `10.5281/zenodo.16887791` | `10.5281/zenodo.16887799` |
| Symergetics | `10.5281/zenodo.17114390` | `10.5281/zenodo.17114383` | `10.5281/zenodo.17114389` |

The selection follows the DataCite record type and version relations inspected
on 14 July 2026: the paper records are text outputs that declare the retained
identifiers as earlier versions, whereas the companion records are software
outputs linked to repository tags. The pinned checkout’s README and generated
metadata are preserved as observed locations in
`data/upstream_metadata_audit.yaml`. The citation ledger and upstream manifest
must agree with the canonical paper DOI, and the validator fails if they drift.
This is a small but important instance of the paper’s thesis: a trustworthy
whole is not one that erases local disagreement, but one that keeps the
relations among records inspectable.

## Rights Are Part of the Argument

The rights matrix distinguishes project code, provider-supplied Blake payloads,
private Fuller records, and generated geometry. Public preflight rejects raw
private or provider-supplied payloads; the artifact exposes code, manifests,
checksums, source URLs, aggregates, and rights decisions only.
