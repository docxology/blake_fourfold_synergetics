"""Typed manuscript numbers from the cited ledgers and exact geometry."""

from __future__ import annotations

from datetime import date
import json
from pathlib import Path
import re

from .evidence import fuller_manifest_is_synthetic, load_yaml, private_section_manifest_path
from .geometry import TetrahedronModel


def write_render_evidence(root: Path) -> Path:
    """Give Template provenance for publication dates, locators and computed values."""
    claims = []

    def record(field: str, value: int | str, path: Path, source: str, tier: str) -> None:
        claims.append({
            "id": field,
            "kind": "number",
            "value": str(value),
            "source_path": path.relative_to(root).as_posix(),
            "source": source,
            "source_tier": tier,
        })

    citations = root / "data/citation_ledger.yaml"
    fuller = next(row for row in load_yaml(citations)["citations"] if row["key"] == "fullerconjecture2026")
    published = date.fromisoformat(str(fuller["publication_date"]))
    record("fuller-conjecture-publication-day", published.day, citations,
           f"The Fuller Conjecture publication date {published.isoformat()}", "bibliography")

    audit = root / "data/upstream_metadata_audit.yaml"
    verified = date.fromisoformat(str(load_yaml(audit)["verified_on"]))
    record("upstream-doi-audit-day", verified.day, audit,
           f"Recorded upstream DOI audit date {verified.isoformat()}", "data_source")

    locators = root / "data/locator_ledger.yaml"
    jerusalem = next(row for row in load_yaml(locators)["locators"] if row["citation_key"] == "blake1794jerusalem")
    plate, page = re.findall(r"(?:plate|Erdman p\.) (\d+)", jerusalem["canonical"])
    record("jerusalem-plate", plate, locators, "Blake’s Jerusalem plate locator", "bibliography")
    record("jerusalem-erdman-page", page, locators, "Erdman’s edition of Blake’s Jerusalem", "bibliography")

    geometry = root / "src/fourfold_vision/geometry.py"
    volume = TetrahedronModel().volume()
    record("cartesian-volume-numerator", volume.numerator, geometry,
           f"Exact Cartesian tetrahedron volume {volume}", "data_source")
    record("cartesian-volume-denominator", volume.denominator, geometry,
           f"Exact Cartesian tetrahedron volume {volume}", "data_source")

    manifest_path = private_section_manifest_path(root)
    manifest = load_yaml(manifest_path)
    if fuller_manifest_is_synthetic(manifest_path, manifest):
        record("synthetic-fuller-section-record-count", len(manifest["sections"]), manifest_path,
               "Number of invented Fuller section fixture records", "data_source")
    else:
        record("fuller-metadata-section-record-count", len(manifest["sections"]), manifest_path,
               "Number of entries in the local metadata-only Fuller manifest", "data_source")

    output = root / "output/data/fourfold_render_claim_ledger.json"
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(json.dumps({"claims": claims}, indent=2) + "\n", encoding="utf-8")
    return output
