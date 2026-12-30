import importlib.util
import json
import logging
import re
import shutil
import subprocess
import sys
from pathlib import Path

import pytest

from fourfold_vision.manuscript_variables import (
    TOKEN_RE,
    _load_cached_upstream,
    generate_variables,
    manuscript_tokens,
    save_variables,
    unresolved_tokens,
)
from fourfold_vision.upstream_analysis import write_upstream_analysis


ROOT = Path(__file__).resolve().parents[1]


def _load_hydration_script():
    spec = importlib.util.spec_from_file_location(
        "z_generate_manuscript_variables", ROOT / "scripts/z_generate_manuscript_variables.py"
    )
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def _complete_summary() -> dict[str, object]:
    from fourfold_vision.manuscript_variables import REQUIRED_SUMMARY_KEYS

    return {key: 0 for key in REQUIRED_SUMMARY_KEYS}


def test_cached_upstream_loader_rejects_unusable_documents(tmp_path: Path) -> None:
    missing = tmp_path / "missing.json"
    assert _load_cached_upstream(missing) is None

    corrupt = tmp_path / "corrupt.json"
    corrupt.write_text("{not json", encoding="utf-8")
    assert _load_cached_upstream(corrupt) is None

    not_a_dict = tmp_path / "list.json"
    not_a_dict.write_text("[1, 2, 3]", encoding="utf-8")
    assert _load_cached_upstream(not_a_dict) is None

    wrong_schema = tmp_path / "schema.json"
    wrong_schema.write_text(json.dumps({"schema_version": 1, "summary": _complete_summary()}), encoding="utf-8")
    assert _load_cached_upstream(wrong_schema) is None

    incomplete = tmp_path / "incomplete.json"
    incomplete.write_text(json.dumps({"schema_version": 2, "summary": {"upstream_surfaces": 5}}), encoding="utf-8")
    assert _load_cached_upstream(incomplete) is None

    valid = tmp_path / "valid.json"
    valid.write_text(json.dumps({"schema_version": 2, "summary": _complete_summary()}), encoding="utf-8")
    loaded = _load_cached_upstream(valid)
    assert loaded is not None
    assert set(loaded["summary"]) == set(_complete_summary())


def test_generate_variables_rebuilds_on_schema_invalid_cache(tmp_path: Path, caplog) -> None:
    project = tmp_path / "project"
    shutil.copytree(ROOT / "data", project / "data")
    fresh = generate_variables(project)

    cache = project / "output/data/upstream_analysis.json"
    cache.parent.mkdir(parents=True, exist_ok=True)
    # Schema-invalid cache: summary present but missing required keys. Pre-fix,
    # this was trusted blindly and later KeyError'd (or diverged) instead of
    # rebuilding.
    cache.write_text(json.dumps({"schema_version": 2, "summary": {"upstream_surfaces": 999}}), encoding="utf-8")

    with caplog.at_level(logging.WARNING):
        hydrated = generate_variables(project)

    assert hydrated["UPSTREAM_SURFACES"] == fresh["UPSTREAM_SURFACES"]
    assert hydrated["UPSTREAM_SURFACES"] != "999"
    assert any("upstream analysis" in record.message.lower() for record in caplog.records)


def test_hydration_gate_rejects_degraded_upstream(tmp_path: Path) -> None:
    module = _load_hydration_script()
    degraded = tmp_path / "analysis.json"
    degraded.write_text(
        json.dumps(
            {
                "schema_version": 2,
                "public_checkouts": {
                    name: {"available": False}
                    for name in ("blake", "quadmath", "symergetics", "quadcraft")
                },
                "summary": {"quadcraft_checks": 0, "synergetics_volume_ratio": "unavailable"},
                "fuller_private_metadata": {"private": True, "release": "metadata_only"},
            }
        ),
        encoding="utf-8",
    )
    with pytest.raises(SystemExit):
        module.require_healthy_upstream(degraded)


def test_hydration_gate_rejects_surface_and_execution_degraded_upstream(tmp_path: Path) -> None:
    module = _load_hydration_script()
    from fourfold_vision.manuscript_variables import REQUIRED_SUMMARY_KEYS

    summary = {key: 0 for key in REQUIRED_SUMMARY_KEYS}
    summary["synergetics_volume_ratio"] = "unavailable"
    degraded = tmp_path / "analysis.json"
    degraded.write_text(
        json.dumps(
            {
                "schema_version": 2,
                "summary": summary,
                "public_checkouts": {
                    name: {"available": True, "pin_matches": True, "clean": True}
                    for name in ("blake", "quadmath", "symergetics", "quadcraft")
                },
                "blake": {"surface": {"selected_tree_hashes": {}}},
                "quadmath": {"surface": {}, "execution": {}},
                "symergetics": {"surface": {}, "execution": {}},
                "quadcraft": {"surface": {}, "execution": {}},
                "fuller_private_metadata": {"private": True, "release": "metadata_only"},
            }
        ),
        encoding="utf-8",
    )
    with pytest.raises(SystemExit):
        module.require_healthy_upstream(degraded)


def test_hydration_gate_accepts_a_healthy_upstream(tmp_path: Path) -> None:
    module = _load_hydration_script()
    healthy = write_upstream_analysis(ROOT, tmp_path / "analysis.json")
    # Real, non-degraded analysis in this environment must pass the gate.
    module.require_healthy_upstream(healthy)


def test_fixture_count_uses_current_manifest_even_with_stale_cache(tmp_path: Path) -> None:
    project = tmp_path / "project"
    shutil.copytree(ROOT / "data", project / "data")
    analysis = project / "output/data/upstream_analysis.json"
    analysis.parent.mkdir(parents=True)
    summary = _complete_summary()
    summary.update(fuller_sections=999, private_metadata_matches=999, private_metadata_status="verified")
    analysis.write_text(json.dumps({"schema_version": 2, "summary": summary}), encoding="utf-8")

    variables = generate_variables(project)

    assert variables["FULLER_SECTION_INPUT"].startswith("14 synthetic fixture records")
    assert "999" not in variables["FULLER_SECTION_VERIFICATION"]
    assert "Synthetic fixture preview" in variables["FULLER_PREVIEW_NOTE"]
    assert variables["FULLER_EDITION_LABEL"] == "Unpublished synthetic fixture preview"
    assert "invented section identifiers" in variables["FULLER_SECTION_CAPTION"]


def test_all_manuscript_tokens_are_generated() -> None:
    variables = generate_variables(ROOT)
    source = "\n".join(path.read_text(encoding="utf-8") for path in (ROOT / "docs/manuscript").glob("*.md"))
    tokens = set(re.findall(r"\{\{([A-Z0-9_]+)\}\}", source))
    assert tokens <= set(variables)
    assert variables["GEOMETRY_INVARIANTS"] == "passed"
    assert variables["WARRANT_CLASS_COUNT"] == "5"
    assert variables["GRAPH_OUTPUT_COUNT"] == "2"
    assert variables["VALID_FRAME_CARDINALITIES"] == "1, 2, or 3"


def test_abstract_is_one_citation_free_source_attributed_paragraph() -> None:
    source = (ROOT / "docs/manuscript/00_abstract.md").read_text(encoding="utf-8")
    variables = generate_variables(ROOT)
    # Hydrate from the source so a clean checkout without output/manuscript is
    # still exercised instead of asserting against unresolved source tokens.
    hydrated = TOKEN_RE.sub(lambda match: variables[match.group(1)], source)
    hydrated_path = ROOT / "output/manuscript/00_abstract.md"
    if hydrated_path.exists():
        resolved = hydrated_path.read_text(encoding="utf-8")
        assert not TOKEN_RE.search(resolved)
        assert "[@" not in resolved
    body = hydrated.split("\n", 1)[1].strip()
    paragraphs = [paragraph.strip() for paragraph in re.split(r"\n\s*\n", body) if paragraph.strip()]
    assert len(paragraphs) == 1
    assert "[@" not in body
    assert "{{" not in body
    assert "Synergetics University" in body
    assert "there exists a line of reasoning that presents Fuller’s synergetic vision as a philosophical system" in body


def test_runtime_counts_are_not_frozen_in_the_manuscript_source() -> None:
    source = "\n".join(
        path.read_text(encoding="utf-8")
        for path in (ROOT / "docs/manuscript").glob("*.md")
        if path.name not in {"AGENTS.md", "README.md", "SYNTAX.md"}
    )
    assert "Four statement types are kept separate" not in source
    assert "The graph has two outputs" not in source
    assert "samples 720" not in source
    assert "eight-check geometric identity" not in source


def test_token_map_is_string_valued_and_round_trips(tmp_path: Path) -> None:
    variables = generate_variables(ROOT)
    output = save_variables(variables, tmp_path / "manuscript_variables.json")
    assert output.exists()
    assert all(isinstance(value, str) for value in variables.values())
    assert manuscript_tokens(ROOT) <= set(variables)
    assert unresolved_tokens(tmp_path) == set()


def test_token_hydration_script_writes_resolved_tree() -> None:
    result = subprocess.run(
        [sys.executable, str(ROOT / "scripts/z_generate_manuscript_variables.py")],
        cwd=ROOT,
        capture_output=True,
        text=True,
        check=False,
    )
    assert result.returncode == 0, result.stderr + result.stdout
    assert unresolved_tokens(ROOT / "output/manuscript") == set()
    manifest = ROOT / "data/fuller_section_manifest.yaml"
    if not manifest.exists():
        from fourfold_vision.evidence import load_yaml

        preview = load_yaml(ROOT / "output/manuscript/config.yaml")
        assert "Synthetic Fixture Preview" in preview["paper"]["title"]
        from fourfold_vision import __version__

        assert preview["paper"]["version"] == __version__
        assert "date" not in preview["paper"]
        assert {"doi", "concept_doi", "doi_status", "suggested_citation"}.isdisjoint(preview["publication"])
        assert "doi" in load_yaml(ROOT / "docs/manuscript/config.yaml")["publication"]


def test_all_citation_keys_used_by_manuscript_exist_in_bib() -> None:
    source = "\n".join(path.read_text(encoding="utf-8") for path in (ROOT / "docs/manuscript").glob("0*.md"))
    used = set(re.findall(r"@([a-z][a-z0-9_]+)", source))
    used -= {"fig", "sec", "eq", "tbl"}
    bib = (ROOT / "docs/manuscript/references.bib").read_text(encoding="utf-8")
    defined = set(re.findall(r"@(?:article|book|incollection|misc)\{([a-z][a-z0-9_]+)", bib))
    assert used <= defined


def test_render_evidence_binds_synthetic_counts_and_citations(tmp_path: Path) -> None:
    from fourfold_vision.evidence import load_yaml
    from fourfold_vision.render_evidence import write_render_evidence

    citations = Path("data/citation_ledger.yaml")
    upstream_audit = Path("data/upstream_metadata_audit.yaml")
    locators = Path("data/locator_ledger.yaml")
    geometry = Path("src/fourfold_vision/geometry.py")
    manifest = Path("data/fuller_section_manifest.synthetic.yaml")
    for relative in (citations, upstream_audit, locators, geometry, manifest):
        target = tmp_path / relative
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(ROOT / relative, target)

    output = write_render_evidence(tmp_path)
    assert output == tmp_path / "output/data/fourfold_render_claim_ledger.json"
    rows = json.loads(output.read_text(encoding="utf-8"))["claims"]
    claims = {row["id"]: row for row in rows}
    expected_bindings = {
        "fuller-conjecture-publication-day": citations,
        "upstream-doi-audit-day": upstream_audit,
        "jerusalem-plate": locators,
        "jerusalem-erdman-page": locators,
        "cartesian-volume-numerator": geometry,
        "cartesian-volume-denominator": geometry,
        "synthetic-fuller-section-record-count": manifest,
    }
    assert len(rows) == len(claims) == len(expected_bindings)
    assert {key: Path(row["source_path"]) for key, row in claims.items()} == expected_bindings
    assert all(row["kind"] == "number" and row["value"].isdecimal() for row in rows)
    count = claims["synthetic-fuller-section-record-count"]
    assert count["value"] == str(len(load_yaml(tmp_path / manifest)["sections"]))
    assert "invented" in count["source"]
