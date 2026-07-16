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


def test_hydration_gate_accepts_a_healthy_upstream(tmp_path: Path) -> None:
    module = _load_hydration_script()
    healthy = write_upstream_analysis(ROOT, tmp_path / "analysis.json")
    # Real, non-degraded analysis in this environment must pass the gate.
    module.require_healthy_upstream(healthy)


def test_all_manuscript_tokens_are_generated() -> None:
    variables = generate_variables(ROOT)
    source = "\n".join(path.read_text(encoding="utf-8") for path in (ROOT / "manuscript").glob("*.md"))
    tokens = set(re.findall(r"\{\{([A-Z0-9_]+)\}\}", source))
    assert tokens <= set(variables)
    assert variables["GEOMETRY_INVARIANTS"] == "passed"
    assert variables["WARRANT_CLASS_COUNT"] == "5"
    assert variables["GRAPH_OUTPUT_COUNT"] == "2"
    assert variables["VALID_FRAME_CARDINALITIES"] == "1, 2, or 3"


def test_abstract_is_one_citation_free_source_attributed_paragraph() -> None:
    abstract_path = ROOT / "output/manuscript/00_abstract.md"
    abstract = (abstract_path if abstract_path.exists() else ROOT / "manuscript/00_abstract.md").read_text(encoding="utf-8")
    body = abstract.split("\n", 1)[1].strip()
    paragraphs = [paragraph.strip() for paragraph in re.split(r"\n\s*\n", body) if paragraph.strip()]
    assert len(paragraphs) == 1
    assert "[@" not in body
    assert "{{" not in body
    assert "Synergetics University" in body
    assert "there exists a line of reasoning that presents Fuller’s synergetic vision as a philosophical system" in body


def test_runtime_counts_are_not_frozen_in_the_manuscript_source() -> None:
    source = "\n".join(
        path.read_text(encoding="utf-8")
        for path in (ROOT / "manuscript").glob("*.md")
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


def test_all_citation_keys_used_by_manuscript_exist_in_bib() -> None:
    source = "\n".join(path.read_text(encoding="utf-8") for path in (ROOT / "manuscript").glob("0*.md"))
    used = set(re.findall(r"@([a-z][a-z0-9_]+)", source))
    used -= {"fig", "sec", "eq", "tbl"}
    bib = (ROOT / "manuscript/references.bib").read_text(encoding="utf-8")
    defined = set(re.findall(r"@(?:article|book|incollection|misc)\{([a-z][a-z0-9_]+)", bib))
    assert used <= defined
