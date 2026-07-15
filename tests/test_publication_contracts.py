from pathlib import Path

from fourfold_vision.evidence import validate_citation_ledger, validate_rights_gate


ROOT = Path(__file__).resolve().parents[1]


def test_all_prior_blake_works_are_required_citation_contracts() -> None:
    required = (
        "blakefuller2023",
        "mathartblake2024",
        "doorsperception2026",
        "beforepragmatism2026",
        "blakejiang2026",
        "bimetalism2026",
        "mappingblake2026",
    )
    assert validate_citation_ledger(ROOT / "data/citation_ledger.yaml", required) == ()


def test_public_rights_gate_rejects_non_public_scope_even_without_raw_payload(tmp_path) -> None:
    rights = tmp_path / "rights.yaml"
    rights.write_text(
        "schema_version: 1\nrights:\n"
        "  - id: derived\n    visibility: public_safe\n    source_scope: private\n"
        "    raw_payload: false\n    decision: test\n",
        encoding="utf-8",
    )
    assert "derived has a non-public source scope" in validate_rights_gate(rights, public_release=True)
