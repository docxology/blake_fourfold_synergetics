# Rights boundary

The private-first build may use local rights-reviewed corpus material, but the
public-safe artifact may contain only project code, licenses, source URLs,
commit pins, manifests, aggregate diagnostics, and generated geometry figures.

The rights gate rejects records marked `private` or `raw_payload: true` during a
public preflight. The current matrix intentionally contains private and
restricted records so that a premature public packaging attempt fails loudly.
