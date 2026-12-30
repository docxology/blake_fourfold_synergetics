# Versioning and releases

`blake_fourfold_synergetics` uses CalVer `YYYY.MM.DD[.N]`. The version
must agree in `pyproject.toml`, the package `__version__` when present,
`CITATION.cff`, and the newest numbered `CHANGELOG.md` heading, including a
planned version. Mark the heading as planned during development and replace
that marker with the release date when the version ships.

The development version is `2026.12.30`. The same value in
`paper.version` identifies synthetic builds. No DOI or release date is
assigned to this build. The preferred citation points to the
[0.3.0 paper](../releases/v0.3.0.md). Its [citation](../releases/v0.3.0/CITATION.cff),
[deposit metadata](../releases/v0.3.0/zenodo.json) and
[manuscript configuration](../releases/v0.3.0/manuscript-config.yaml) retain
the historical release identity.

Before a release, regenerate derived docs, run tests, add release notes under
`docs/releases/`, and tag only with maintainer authorization. Never move or
delete tags or minted DOIs.
