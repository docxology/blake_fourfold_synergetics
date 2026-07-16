# Contributing to Fourfold Vision

This is a public research repository built on a rights-partitioned private
build. Changes should preserve the distinction between historical evidence,
formal computation, interpretation, software provenance, and rights decisions,
and must never introduce private-corpus material into the tracked tree.

Before a substantive change:

1. add or update the relevant ledger and epistemic status;
2. implement domain logic under `src/fourfold_vision/`;
3. add a deterministic, no-mock test in the matching test module;
4. regenerate figures, statistics, hydrated manuscript, and validation reports;
5. render through the sibling `docxology/template` checkout;
6. inspect the PDF and browser viewer before pushing.

Do not vendor upstream repositories or commit private raw corpus material. Cite
upstream code by repository, pinned commit, selected surface, license, and DOI
when available. If a claim is interpretive, say so in the manuscript and in the
claim ledger.
