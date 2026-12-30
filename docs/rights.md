# Rights boundary

The [public release allowlist](../data/public_release_allowlist.yaml) defines
the export selection. It includes project source, metadata, manuscript
sources, and specified generated outputs such as the visibility statistics
and registered figures. The labeled synthetic preview has its own render
provenance. It can include the fixture section aggregate, whose PNG is
explicitly excluded from the public release selection. The combined HTML and
the evidence chapter HTML depend on that PNG. They remain local previews
along with the corresponding generated intermediates. Rebuild them with
the fixture and keep their relative figure directory in place.

The PDF audit accepts one matching plot on the caption page. The pinned
slide renderer may put the image and its numbered caption on consecutive
frames with the same heading. The second frame must contain only the
heading and caption. HTML captions must belong to the same figure.

For a public check, start without an active private section manifest. The
figure registry must bind the labeled synthetic plot to the current synthetic
manifest. The audit rebuilds just that plot in a temporary directory from
the explicit fixture so a mislabeled registry cannot certify an old image.
The file digest checks the local PNG. A separate RGB digest covers
its dimensions and pixel samples so lossless PDF re-encoding is harmless.
The audit uses Poppler to check the caption in the combined PDF and evidence
deck and compare the corresponding embedded plot with that digest.
It also checks the two local HTML previews for the synthetic caption and a
working link to the same PNG. An unreadable render or missing inspection tool
blocks the audit. Keep the private build separate and retain its records.

These checks address the known section figure and its labels. Other rights,
licensing and human review decisions still apply to the complete export.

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
