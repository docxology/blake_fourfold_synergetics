# Test map

Tests are split by contract so that a failure says which layer has broken:

- `test_models.py` checks constructor-level state and observation contracts.
- `test_geometry.py` checks rational coordinates, volume, projection, atlas
  coverage, and negative controls.
- `test_statistics.py` checks deterministic camera sampling and the
  machine-readable face-count diagnostic.
- `test_argument_graph.py` checks source-backed nodes, typed edges, and the
  golden-thread path.
- `test_evidence.py` checks citation, claim, fonds, DOI, provenance, and rights
  ledgers, including fail-closed malformed fixtures.
- `test_publication_contracts.py` checks the prior Blake portfolio and public
  release scope.
- `test_rendered_release.py` checks real synthetic plots, PDF captions and
  embedded images, HTML preview paths and rejected provenance. It requires
  Poppler's `pdftotext` and `pdfimages`.
- `test_figures_and_viewer.py` checks generated figure files, registry metadata,
  and browser surface strings.
- `test_manuscript.py` checks token hydration and bibliography resolution.
- `test_upstreams.py` checks real public checkout adapters when the local cache
  is present and graceful metadata-only behavior when it is absent.
- `test_cli.py` exercises the project’s actual build and validation commands.

The suite uses deterministic files and real mathematical implementations. It
does not use mocks or synthetic upstream API replacements. Tests that require
the public upstream cache are explicit integration tests; private corpus access
is never required.
