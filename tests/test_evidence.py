import hashlib
import json
from pathlib import Path
import subprocess

from fourfold_vision.evidence import (
    load_yaml,
    load_evidence_claims,
    pins_from_manifest,
    private_section_manifest_path,
    PRIVATE_SECTION_MANIFEST,
    SYNTHETIC_SECTION_MANIFEST,
    validate_bibliography,
    validate_citation_ledger,
    validate_claim_ledger,
    validate_cover_manifest,
    validate_fuller_conjecture_metadata,
    validate_anchor_baseline,
    validate_fonds_manifest,
    validate_private_section_manifest,
    validate_locator_ledger,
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
    assert validate_private_section_manifest(private_section_manifest_path(ROOT)) == ()
    assert validate_claim_ledger(ROOT / "data/claim_ledger.yaml", citation_keys) == ()
    assert validate_cover_manifest(ROOT / "data/cover_manifest.yaml") == ()
    assert validate_bibliography(ROOT / "data/citation_ledger.yaml", ROOT / "docs/manuscript/references.bib", ROOT / "docs/manuscript") == ()
    assert validate_synergetics_university_ledger(ROOT / "data/synergetics_university_ledger.yaml", citation_keys) == ()
    assert validate_fuller_conjecture_metadata(
        ROOT / "data/citation_ledger.yaml",
        ROOT / "data/synergetics_university_ledger.yaml",
        ROOT / "docs/manuscript/references.bib",
    ) == ()
    assert validate_title_map(ROOT / "data/title_map.yaml", ROOT / "docs/manuscript") == ()
    claim_ids = {record["id"] for record in load_yaml(ROOT / "data/claim_ledger.yaml")["claims"]}
    assert validate_locator_ledger(ROOT / "data/locator_ledger.yaml", citation_keys, claim_ids) == ()
    assert validate_anchor_baseline(ROOT / "data/anchor_baseline.yaml", ROOT / "docs/manuscript") == ()
    assert validate_publication_config(ROOT / "docs/manuscript/config.yaml") == ()
    assert len(load_evidence_claims(ROOT / "data/claim_ledger.yaml")) == 15


def test_publication_config_rejects_minted_status_without_valid_doi(tmp_path: Path) -> None:
    """A minted DOI status must carry a real Zenodo DOI, not an empty or malformed one."""
    import yaml

    archive = ROOT / "docs/releases/v0.3.0/manuscript-config.yaml"
    assert validate_publication_config(archive) == ()
    document = yaml.safe_load(archive.read_text(encoding="utf-8"))
    assert document["publication"]["doi_status"] == "minted"
    # Known-bad: claims minted but the DOI is empty (the pre-fix code accepted
    # only forthcoming+empty and would have mis-flagged the real minted config).
    document["publication"]["doi"] = ""
    bad_empty = tmp_path / "minted_empty.yaml"
    bad_empty.write_text(yaml.safe_dump(document), encoding="utf-8")
    assert any("valid Zenodo DOI" in e for e in validate_publication_config(bad_empty))

    document["publication"]["doi"] = "not-a-doi"
    bad_malformed = tmp_path / "minted_malformed.yaml"
    bad_malformed.write_text(yaml.safe_dump(document), encoding="utf-8")
    assert any("valid Zenodo DOI" in e for e in validate_publication_config(bad_malformed))

    document["publication"]["doi_status"] = "bogus"
    document["publication"]["doi"] = "10.5281/zenodo.21388457"
    bad_status = tmp_path / "bad_status.yaml"
    bad_status.write_text(yaml.safe_dump(document), encoding="utf-8")
    assert any("forthcoming' or 'minted" in e for e in validate_publication_config(bad_status))


def test_public_rights_gate_rejects_private_payloads() -> None:
    errors = validate_rights_gate(ROOT / "data/rights_matrix.yaml", public_release=True)
    assert any("private_synergetics" in error for error in errors)
    assert any("provider_supplied" in error for error in errors)


def test_public_release_gate_passes_by_explicitly_excluding_private_inputs() -> None:
    from fourfold_vision.release import validate_public_release

    assert validate_public_release(ROOT, write_manifest=False) == ()


def test_public_release_gate_rejects_symlinks_and_unallowlisted_files(tmp_path: Path) -> None:
    from fourfold_vision.release import validate_public_release

    project = tmp_path / "project"
    (project / "data").mkdir(parents=True)
    (project / "data/secret.txt").write_text("private", encoding="utf-8")
    (project / "data/link.txt").symlink_to(project / "data/secret.txt")
    allowlist = project / "data/allowlist.yaml"
    allowlist.write_text(
        "schema_version: 1\nrelease_name: test\naudit_date: 2026-07-15\n"
        "include: [data/link.txt]\nexclude: []\nrights_policy: test\n",
        encoding="utf-8",
    )
    errors = validate_public_release(project, allowlist, tmp_path / "manifest.json")
    assert any("symlink" in error for error in errors)
    assert any("outside public release allowlist" in error for error in errors)


def test_public_release_manifest_is_written(tmp_path: Path) -> None:
    from fourfold_vision.release import validate_public_release

    manifest = tmp_path / "manifest.json"
    assert validate_public_release(ROOT, manifest_path=manifest) == ()
    assert manifest.exists()
    assert json.loads(manifest.read_text())["status"] == "pass"


def test_public_release_reports_malformed_figure_registry(tmp_path: Path) -> None:
    from fourfold_vision.release import validate_public_release

    project = tmp_path / "project"
    (project / "data").mkdir(parents=True)
    (project / "output/figures").mkdir(parents=True)
    (project / "data/source.txt").write_text("public\n", encoding="utf-8")
    allowlist = project / "data/allowlist.yaml"
    allowlist.write_text(
        "schema_version: 1\nrelease_name: test\naudit_date: 2026-07-15\n"
        "include: [data/source.txt, output/figures/figure_registry.json]\n"
        "exclude: []\nrights_policy: test\n",
        encoding="utf-8",
    )
    registry = project / "output/figures/figure_registry.json"
    manifest = project / "output/reports/public_release_manifest.json"

    registry.write_text("{not json", encoding="utf-8")
    errors = validate_public_release(project, allowlist, manifest)
    assert any("figure registry unreadable" in error for error in errors)
    written = json.loads(manifest.read_text(encoding="utf-8"))
    assert written["status"] == "failed"
    assert any("figure registry unreadable" in error for error in written["errors"])

    registry.write_text("[]", encoding="utf-8")
    errors = validate_public_release(project, allowlist, manifest)
    assert any("figure registry must be a mapping" in error for error in errors)
    assert json.loads(manifest.read_text(encoding="utf-8"))["status"] == "failed"


def test_public_release_manifest_records_only_tracked_files(tmp_path: Path) -> None:
    from fourfold_vision.release import validate_public_release

    project = tmp_path / "project"
    (project / "data").mkdir(parents=True)
    (project / "output/data").mkdir(parents=True)
    (project / "data/source.txt").write_text("public\n", encoding="utf-8")
    (project / "output/data/visibility_statistics.json").write_text("{}\n", encoding="utf-8")
    subprocess.run(["git", "init", "-q"], cwd=project, check=True)
    subprocess.run(["git", "add", "data/source.txt"], cwd=project, check=True)
    allowlist = tmp_path / "allowlist.yaml"
    allowlist.write_text(
        "schema_version: 1\nrelease_name: test\naudit_date: 2026-07-15\n"
        "include: [data/source.txt, output/data/**]\n"
        "exclude: []\nrights_policy: test\n",
        encoding="utf-8",
    )
    manifest = project / "output/reports/public_release_manifest.json"

    assert validate_public_release(project, allowlist, manifest) == ()
    written = json.loads(manifest.read_text(encoding="utf-8"))
    assert written["status"] == "pass"
    assert [record["path"] for record in written["allowed_files"]] == ["data/source.txt"]


def test_locator_and_anchor_validators_reject_drift(tmp_path: Path) -> None:
    locator = tmp_path / "locator.yaml"
    locator.write_text(
        "schema_version: 1\naudit_date: 2026-07-15\nrequired_citation_keys: [missing]\nlocators: []\n",
        encoding="utf-8",
    )
    assert any("missing required source locator" in error for error in validate_locator_ledger(locator))
    baseline = tmp_path / "baseline.yaml"
    baseline.write_text("schema_version: 1\nanchors: [sec:gone]\ncurrent_anchors: [sec:gone]\n", encoding="utf-8")
    assert any("baseline manuscript anchor" in error for error in validate_anchor_baseline(baseline, ROOT / "docs/manuscript"))


def test_anchor_baseline_requires_recorded_current_anchors(tmp_path: Path) -> None:
    baseline = tmp_path / "baseline.yaml"
    # A real existing manuscript anchor, valid schema, but NO current_anchors key.
    # Pre-fix, `document.get("current_anchors", actual)` defaulted to the computed
    # anchors and passed vacuously; a missing baseline must be an explicit failure.
    baseline.write_text("schema_version: 1\nanchors: [sec:abstract]\n", encoding="utf-8")
    errors = validate_anchor_baseline(baseline, ROOT / "docs/manuscript")
    assert any("current_anchors" in error for error in errors)


def test_locator_validator_checks_status_roles_checksums_and_references(tmp_path: Path) -> None:
    locator = tmp_path / "locator.yaml"
    locator.write_text(
        "schema_version: 0\naudit_date: bad\nrequired_citation_keys: [x]\nrequired_claim_ids: [c]\n"
        "locators:\n  - citation_key: x\n    source_role: wrong\n    source_status: verified\n    canonical: nope\n    stable_locator: s\n    quote_locator: q\n    rights_status: bad\n    claim_ids: [unknown]\n    manuscript_sections: [unknown]\n    retrieval_sha256: bad\n",
        encoding="utf-8",
    )
    errors = validate_locator_ledger(locator, {"known"}, {"known_claim"}, {"known_section"})
    assert any("schema_version" in error for error in errors)
    assert any("invalid source_role" in error for error in errors)
    assert any("invalid retrieval checksum" in error for error in errors)
    assert any("missing required claim locator" in error for error in errors)


def test_fuller_conjecture_metadata_validator_rejects_misattribution(tmp_path: Path) -> None:
    citations = tmp_path / "citations.yaml"
    citations.write_text(
        "citations:\n  - key: fullerconjecture2026\n    author: Friedman\n"
        "    publication_date: 2026-07-15\n    url: https://wrong.example/fuller\n",
        encoding="utf-8",
    )
    syu = tmp_path / "syu.yaml"
    syu.write_text(
        "records:\n  - citation_key: fullerconjecture2026\n    author: Friedman\n"
        "    publication_date: 2026-07-15\n    url: https://wrong.example/fuller\n",
        encoding="utf-8",
    )
    bib = tmp_path / "references.bib"
    bib.write_text(
        "@misc{fullerconjecture2026,\n  author = {Friedman, Daniel},\n"
        "  year = {2026},\n  url = {https://wrong.example/fuller}\n}\n",
        encoding="utf-8",
    )
    errors = validate_fuller_conjecture_metadata(citations, syu, bib)
    assert any("author must be Synergetics University" in error for error in errors)
    assert any("date must be 2026-07-14" in error for error in errors)


def test_provenance_manifest_is_deterministic(tmp_path: Path) -> None:
    first = write_provenance_manifest(ROOT / "data/upstream_manifest.yaml", ROOT / "data/citation_ledger.yaml", tmp_path / "one.json")
    second = write_provenance_manifest(ROOT / "data/upstream_manifest.yaml", ROOT / "data/citation_ledger.yaml", tmp_path / "two.json")
    assert json.loads(first.read_text()) == json.loads(second.read_text())
    assert json.loads(first.read_text())["citation_count"] == 51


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


def test_section_manifest_resolution_prefers_the_private_file_when_present(tmp_path: Path) -> None:
    """A private build keeps its own manifest; the stand-in never displaces it."""
    (tmp_path / "data").mkdir()
    private = tmp_path / PRIVATE_SECTION_MANIFEST
    private.write_text("private: true\nrelease: metadata_only\nsections: []\n", encoding="utf-8")
    (tmp_path / SYNTHETIC_SECTION_MANIFEST).write_text(
        (ROOT / SYNTHETIC_SECTION_MANIFEST).read_text(encoding="utf-8"), encoding="utf-8"
    )
    assert private_section_manifest_path(tmp_path) == private


def test_section_manifest_resolution_does_not_require_the_private_file(tmp_path: Path) -> None:
    """Without the private manifest the same schema resolves from the committed stand-in.

    This is the public build's whole contract: the private corpus metadata is
    gitignored and excluded from the release, so the report builder, the aggregate
    figure and the validators run over a stand-in that declares itself synthetic
    rather than crashing or being skipped.
    """
    (tmp_path / "data").mkdir()
    stand_in = ROOT / SYNTHETIC_SECTION_MANIFEST
    (tmp_path / SYNTHETIC_SECTION_MANIFEST).write_bytes(stand_in.read_bytes())
    resolved = private_section_manifest_path(tmp_path)
    assert resolved == tmp_path / SYNTHETIC_SECTION_MANIFEST
    assert validate_private_section_manifest(resolved) == ()
    document = load_yaml(resolved)
    assert document["synthetic"] is True
    assert document["private"] is True
    assert document["release"] == "metadata_only"
    assert len(document["sections"]) == 14


def test_committed_stand_in_matches_its_own_claims() -> None:
    """The stand-in resolves for this checkout and every blob sha is reproducible.

    The shas are the SHA-1 of each section id, so the marker is checkable rather
    than merely asserted: nothing here can be a private corpus hash by accident.
    """
    resolved = private_section_manifest_path(ROOT)
    document = load_yaml(resolved)
    if resolved.name == Path(SYNTHETIC_SECTION_MANIFEST).name:
        assert document["synthetic"] is True
        for section in document["sections"]:
            identifier = str(section["id"])
            assert hashlib.sha1(identifier.encode()).hexdigest() == section["blob_sha"]
    assert validate_private_section_manifest(resolved) == ()
