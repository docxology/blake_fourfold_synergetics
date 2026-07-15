import json
from pathlib import Path

from fourfold_vision.evidence import (
    load_yaml,
    load_evidence_claims,
    pins_from_manifest,
    validate_bibliography,
    validate_citation_ledger,
    validate_claim_ledger,
    validate_cover_manifest,
    validate_fonds_manifest,
    validate_private_section_manifest,
    validate_publication_config,
    validate_rights_gate,
    validate_source_ledger,
    validate_surface_manifest,
    validate_synergetics_university_ledger,
    validate_title_map,
    validate_upstream_metadata_audit,
    validate_upstream_manifest,
    write_provenance_manifest,
)


ROOT = Path(__file__).resolve().parents[1]


def test_project_ledgers_pass_private_build_validation() -> None:
    assert validate_citation_ledger(ROOT / "data/citation_ledger.yaml") == ()
    assert validate_upstream_manifest(ROOT / "data/upstream_manifest.yaml") == ()
    assert validate_upstream_metadata_audit(
        ROOT / "data/upstream_metadata_audit.yaml",
        ROOT / "data/upstream_manifest.yaml",
        ROOT / "data/citation_ledger.yaml",
    ) == ()
    assert validate_rights_gate(ROOT / "data/rights_matrix.yaml", public_release=False) == ()
    assert len(pins_from_manifest(ROOT / "data/upstream_manifest.yaml")) == 5
    citation_keys = {record["key"] for record in load_yaml(ROOT / "data/citation_ledger.yaml")["citations"]}
    assert validate_source_ledger(ROOT / "data/source_ledger.yaml", citation_keys) == ()
    assert validate_fonds_manifest(ROOT / "data/fonds_manifest.yaml", citation_keys) == ()
    assert validate_surface_manifest(ROOT / "data/upstream_surface_manifest.yaml", citation_keys) == ()
    assert validate_private_section_manifest(ROOT / "data/fuller_section_manifest.yaml") == ()
    assert validate_claim_ledger(ROOT / "data/claim_ledger.yaml", citation_keys) == ()
    assert validate_cover_manifest(ROOT / "data/cover_manifest.yaml") == ()
    assert validate_bibliography(ROOT / "data/citation_ledger.yaml", ROOT / "manuscript/references.bib", ROOT / "manuscript") == ()
    assert validate_synergetics_university_ledger(ROOT / "data/synergetics_university_ledger.yaml", citation_keys) == ()
    assert validate_title_map(ROOT / "data/title_map.yaml", ROOT / "manuscript") == ()
    assert validate_publication_config(ROOT / "manuscript/config.yaml") == ()
    assert len(load_evidence_claims(ROOT / "data/claim_ledger.yaml")) == 14


def test_public_rights_gate_rejects_private_payloads() -> None:
    errors = validate_rights_gate(ROOT / "data/rights_matrix.yaml", public_release=True)
    assert any("private_synergetics" in error for error in errors)
    assert any("provider_supplied" in error for error in errors)


def test_provenance_manifest_is_deterministic(tmp_path: Path) -> None:
    first = write_provenance_manifest(ROOT / "data/upstream_manifest.yaml", ROOT / "data/citation_ledger.yaml", tmp_path / "one.json")
    second = write_provenance_manifest(ROOT / "data/upstream_manifest.yaml", ROOT / "data/citation_ledger.yaml", tmp_path / "two.json")
    assert json.loads(first.read_text()) == json.loads(second.read_text())
    assert json.loads(first.read_text())["citation_count"] == 50


def test_provenance_manifest_can_include_project_ledgers(tmp_path: Path) -> None:
    output = write_provenance_manifest(
        ROOT / "data/upstream_manifest.yaml",
        ROOT / "data/citation_ledger.yaml",
        tmp_path / "provenance.json",
        project_root=ROOT,
    )
    document = json.loads(output.read_text())
    assert "data/claim_ledger.yaml" in document["ledger_checksums"]
    assert "data/cover_manifest.yaml" in document["ledger_checksums"]
    assert document["cover_artifact"]["sha256"] == "47e95339881029ebbf68bd60d40ae2a3fd78d4991bc972e429c5a542368fa1f9"
    assert document["claim_ids"][-1] == "visibility_cardinality"


def test_invalid_ledgers_report_missing_fields(tmp_path: Path) -> None:
    bad_citations = tmp_path / "citations.yaml"
    bad_citations.write_text("citations:\n  - key: duplicate\n    title: x\n  - key: duplicate\n    title: y\n", encoding="utf-8")
    errors = validate_citation_ledger(bad_citations, ("required",))
    assert "duplicate citation key: duplicate" in errors
    assert "duplicate has neither DOI/URL nor author/year provenance" in errors
    assert "missing required citation: required" in errors


def test_bibliography_validator_rejects_manuscript_keys_outside_ledger(tmp_path: Path) -> None:
    citation_path = tmp_path / "citations.yaml"
    citation_path.write_text(
        "citations:\n  - key: known\n    title: Known\n    kind: test\n    url: https://example.com/known\n",
        encoding="utf-8",
    )
    bibliography_path = tmp_path / "references.bib"
    bibliography_path.write_text(
        "@misc{known, title={Known}}\n@misc{unledgered, title={Unledgered}}\n",
        encoding="utf-8",
    )
    manuscript_dir = tmp_path / "manuscript"
    manuscript_dir.mkdir()
    (manuscript_dir / "chapter.md").write_text("An unledgered citation [@unledgered].\n", encoding="utf-8")
    errors = validate_bibliography(citation_path, bibliography_path, manuscript_dir)
    assert "manuscript citation missing from ledger: unledgered" in errors


def test_metadata_audit_rejects_canonical_doi_drift(tmp_path: Path) -> None:
    audit = tmp_path / "audit.yaml"
    audit.write_text(
        "schema_version: 1\n"
        "verified_on: 2026-07-14\n"
        "audits:\n"
        "  - upstream: quadmath\n"
        "    citation_key: quadmath2025\n"
        "    canonical_record:\n"
        "      doi: 10.5281/zenodo.99999999\n"
        "      record_type: paper\n"
        "      title: QuadMath\n"
        "      basis: test\n"
        "    companion_records:\n"
        "      - doi: 10.5281/zenodo.16887791\n"
        "        record_type: software\n"
        "        title: QuadMath\n"
        "        basis: test\n"
        "    observed_identifiers:\n"
        "      - doi: 10.5281/zenodo.99999999\n"
        "    resolution: test\n"
        "    status: resolved\n",
        encoding="utf-8",
    )
    errors = validate_upstream_metadata_audit(
        audit, ROOT / "data/upstream_manifest.yaml", ROOT / "data/citation_ledger.yaml"
    )
    assert "quadmath canonical DOI does not match upstream manifest" in errors


def test_analysis_validator_fails_closed_when_public_checkouts_are_absent(tmp_path: Path) -> None:
    from fourfold_vision.upstream_analysis import build_upstream_analysis, validate_upstream_analysis, write_upstream_analysis

    output = write_upstream_analysis(ROOT, tmp_path / "empty-cache-analysis.json")
    # Rebuild explicitly against an empty checkout root so the negative control
    # exercises the validator rather than relying on the developer cache.
    output.write_text(
        json.dumps(build_upstream_analysis(ROOT, tmp_path / "empty-cache")),
        encoding="utf-8",
    )
    errors = validate_upstream_analysis(output)
    assert "public upstream checkout unavailable: blake" in errors


def test_ledger_validators_fail_closed_on_malformed_records(tmp_path: Path) -> None:
    citations = tmp_path / "citations.yaml"
    citations.write_text(
        "citations:\n  - scalar\n  - {}\n  - key: a\n    title: A\n    kind: test\n  - key: a\n    title: A2\n    kind: test\n",
        encoding="utf-8",
    )
    assert any("not a mapping" in error for error in validate_citation_ledger(citations))
    claims = tmp_path / "claims.yaml"
    claims.write_text(
        "claims:\n  - scalar\n  - {}\n  - id: c\n    status: invalid\n    source_keys: [unknown]\n",
        encoding="utf-8",
    )
    assert validate_claim_ledger(claims, {"known"})
    sources = tmp_path / "sources.yaml"
    sources.write_text(
        "sources:\n  - scalar\n  - {}\n  - id: s\n    citation_keys: [unknown]\n",
        encoding="utf-8",
    )
    assert validate_source_ledger(sources, {"known"})
    fonds = tmp_path / "fonds.yaml"
    fonds.write_text(
        "fonds:\n  - scalar\n  - {}\n  - id: f\n    citation_keys: [unknown]\n",
        encoding="utf-8",
    )
    assert validate_fonds_manifest(fonds, {"known"})
    surfaces = tmp_path / "surfaces.yaml"
    surfaces.write_text(
        "surfaces:\n  - scalar\n  - {}\n  - upstream: u\n    citation_keys: [unknown]\n",
        encoding="utf-8",
    )
    assert validate_surface_manifest(surfaces, {"known"})
    private = tmp_path / "private.yaml"
    private.write_text(
        "private: false\nrelease: raw\nsections:\n  - scalar\n  - {}\n"
        "  - id: s\n    blob_sha: bad\n    size_bytes: nope\n"
        "  - id: s\n    blob_sha: bad\n    size_bytes: 0\n",
        encoding="utf-8",
    )
    assert validate_private_section_manifest(private)
    upstreams = tmp_path / "upstreams.yaml"
    upstreams.write_text(
        "upstreams:\n  - scalar\n  - {}\n  - name: u\n    repository: local\n    source_scope: strange\n    commit: bad\n",
        encoding="utf-8",
    )
    assert validate_upstream_manifest(upstreams)
    rights = tmp_path / "rights.yaml"
    rights.write_text(
        "rights:\n  - scalar\n  - id: r\n    visibility: strange\n    raw_payload: false\n    decision: test\n",
        encoding="utf-8",
    )
    assert validate_rights_gate(rights)


def test_metadata_and_cover_validators_report_structural_failures(tmp_path: Path) -> None:
    audit = tmp_path / "audit.yaml"
    audit.write_text(
        "schema_version: 0\nverified_on: bad\naudits:\n  - scalar\n"
        "  - upstream: unknown\n    citation_key: unknown\n    canonical_record: {}\n"
        "    companion_records: [{}]\n    observed_identifiers: []\n    resolution: ''\n    status: pending\n"
        "  - upstream: quadmath\n    citation_key: unknown\n    canonical_record: {}\n    companion_records: []\n    observed_identifiers: []\n    resolution: ''\n    status: pending\n"
        "  - upstream: quadmath\n    citation_key: unknown\n    canonical_record: {}\n    companion_records: []\n    observed_identifiers: []\n    resolution: ''\n    status: pending\n",
        encoding="utf-8",
    )
    errors = validate_upstream_metadata_audit(
        audit, ROOT / "data/upstream_manifest.yaml", ROOT / "data/citation_ledger.yaml"
    )
    assert any("not a mapping" in error for error in errors)
    cover_root = tmp_path / "cover_project"
    (cover_root / "data").mkdir(parents=True)
    bad_cover = cover_root / "data/cover.yaml"
    bad_cover.write_text("cover: {}\n", encoding="utf-8")
    assert validate_cover_manifest(bad_cover)
