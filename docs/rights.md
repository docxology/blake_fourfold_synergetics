# Rights boundary

The private-first build may use local rights-reviewed corpus material, but the
public-safe artifact may contain only project code, licenses, source URLs,
commit pins, manifests, aggregate diagnostics, and generated geometry figures.

The rights gate rejects records marked `private` or `raw_payload: true` during a
public preflight. The public-release command supplies an explicit exclusion list
for the private/restricted records and then scans the selected files; a payload
outside that allowlist fails loudly. The current matrix therefore documents the
private build while the release manifest proves what was actually selected.

Rights status is not merely a packaging label. It limits what counts as an
inspectable warrant in the paper: private section identifiers can support
provenance and aggregate diagnostics, but they cannot support quotations or
publicly reconstructible claims about section contents. Public code is released
with its upstream commit pins and license metadata; generated figures are
project assets with reproducible source code.
