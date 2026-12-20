# Rights boundary

The [public release allowlist](../data/public_release_allowlist.yaml) defines
the export selection. It includes project source, metadata, manuscript
sources, and specified generated outputs such as the visibility statistics
and registered figures. The labeled synthetic preview has its own render
provenance. It can include the fixture section aggregate, whose PNG is
explicitly excluded from the public release selection.

The public-release command applies the allowlist's file exclusions and rights
record exclusions. The rights check rejects remaining records marked
`private` or `raw_payload: true`. Files encountered by the release scan that
match neither an inclusion nor an explicit exclusion cause errors. The
release manifest records checksums from that scan. See the
[render workflow](reproducibility.md#evidence-and-release-scope) for when CI
generates that manifest and when to audit a final export.

Rights status is not merely a packaging label. It limits what counts as an
inspectable warrant in the paper: private section identifiers can support
provenance and aggregate diagnostics, but they cannot support quotations or
publicly reconstructible claims about section contents. Public code is released
with its upstream commit pins and license metadata; generated figures are
project assets with reproducible source code.
