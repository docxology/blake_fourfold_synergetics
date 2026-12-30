# Verification — blake_fourfold_synergetics

Run these checks from a clean checkout:

```bash
python -m pytest -q
```

| Surface | Verified by |
| --- | --- |
| Tests | `python -m pytest -q` |
| Manuscript sources | files listed in `docs/manuscript/config.yaml` exist, are non-empty, and contain no unresolved placeholders |
| Documentation | `docs/` pages and local links resolve |
| Versioning | development `2026.12.30` agrees across software and preview metadata. The archived paper and deposit retain `0.3.0` |

## Expected results

Tests pass and the repository satisfies the required checks of
`docs/repository-standard.md`. Record exact command output when changing
results, figures, or manuscript claims.

The `docs-and-release` CI job runs `scripts/check_standards.py`
(version consistency, standard docs, manuscript contract) and
`scripts/build_api_docs.py --check` (generated API index freshness).
