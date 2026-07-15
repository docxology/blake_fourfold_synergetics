from pathlib import Path

from fourfold_vision.evidence import load_yaml, validate_citation_ledger, validate_rights_gate, validate_synergetics_university_ledger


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


def test_fuller_conjecture_and_surrounding_reception_cluster_are_citation_contracts() -> None:
    required = (
        "fullerconjecture2026",
        "fuller1979synergetics2",
        "blake1794jerusalem",
        "synu_openletter2026",
        "synu_spelling1_2026",
        "synu_spelling2_2026",
        "synu_spelling3_2026",
        "synu_history2025",
        "synu_greatcircles2026",
        "synu_tension2026",
        "synu_c60_2026",
        "urner1997intro",
        "urner1997xyz",
        "urner1997volume",
        "ault1974visionaryphysics",
        "edmondson1987fuller",
        "davies2024singlevision",
        "erdman1988completeblake",
    )
    assert validate_citation_ledger(ROOT / "data/citation_ledger.yaml", required) == ()
    records = load_yaml(ROOT / "data/citation_ledger.yaml")["citations"]
    fuller = next(record for record in records if record["key"] == "fullerconjecture2026")
    assert fuller["url"] == "https://synergeticsuniversity.substack.com/p/the-fuller-conjecture"
    keys = {record["key"] for record in records}
    assert validate_synergetics_university_ledger(ROOT / "data/synergetics_university_ledger.yaml", keys) == ()


def test_public_rights_gate_rejects_non_public_scope_even_without_raw_payload(tmp_path) -> None:
    rights = tmp_path / "rights.yaml"
    rights.write_text(
        "schema_version: 1\nrights:\n"
        "  - id: derived\n    visibility: public_safe\n    source_scope: private\n"
        "    raw_payload: false\n    decision: test\n",
        encoding="utf-8",
    )
    assert "derived has a non-public source scope" in validate_rights_gate(rights, public_release=True)
