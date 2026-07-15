# Rights boundary

The private-first build may use local rights-reviewed corpus material, but the
public-safe artifact may contain only project code, licenses, source URLs,
commit pins, manifests, aggregate diagnostics, and generated geometry figures.

The rights gate rejects records marked `private` or `raw_payload: true` during a
public preflight. The current matrix intentionally contains private and
restricted records so that a premature public packaging attempt fails loudly.

Rights status is not merely a packaging label. It limits what counts as an
inspectable warrant in the paper: private section identifiers can support
provenance and aggregate diagnostics, but they cannot support quotations or
publicly reconstructible claims about section contents. Public code is released
with its upstream commit pins and license metadata; generated figures are
project assets with reproducible source code.
