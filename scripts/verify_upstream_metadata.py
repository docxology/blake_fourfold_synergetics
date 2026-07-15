"""Verify the recorded DOI resolution against live DataCite metadata.

This is an opt-in network audit. Normal project validation remains deterministic
and validates the checked-in resolution record; this command adds an external
freshness check when a researcher wants to re-run it.
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path
from urllib.request import Request, urlopen

import yaml


def fetch_doi(doi: str) -> dict:
    request = Request(
        f"https://api.datacite.org/dois/{doi}",
        headers={"Accept": "application/vnd.api+json", "User-Agent": "fourfold-vision-metadata-audit"},
    )
    with urlopen(request, timeout=30) as response:  # noqa: S310 - explicit public DataCite endpoint
        return json.load(response)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--audit", type=Path, default=Path("data/upstream_metadata_audit.yaml"))
    args = parser.parse_args()
    document = yaml.safe_load(args.audit.read_text(encoding="utf-8"))
    errors: list[str] = []
    for audit in document.get("audits", []):
        records = [audit["canonical_record"], *audit.get("companion_records", [])]
        for record in records:
            doi = record["doi"]
            payload = fetch_doi(doi)
            attributes = payload.get("data", {}).get("attributes", {})
            title = (attributes.get("titles") or [{}])[0].get("title")
            expected_type = {"paper": "Text", "software": "Software"}.get(record.get("record_type"))
            actual_type = attributes.get("types", {}).get("resourceTypeGeneral")
            if title != record.get("title"):
                errors.append(f"{doi}: title drift ({title!r})")
            if expected_type and actual_type != expected_type:
                errors.append(f"{doi}: type drift ({actual_type!r})")
            print(f"{doi}\t{title}\t{actual_type}")
    if errors:
        raise SystemExit("\n".join(errors))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
