from pathlib import Path
import json
import shutil
import subprocess

import pytest

from fourfold_vision.figures import generate_all_figures, validate_figure_registry
from fourfold_vision.viewer import build_viewer


ROOT = Path(__file__).resolve().parents[1]


def test_committed_figure_registry_matches_checkout() -> None:
    from fourfold_vision.evidence import load_yaml

    claim_ids = {record["id"] for record in load_yaml(ROOT / "data/claim_ledger.yaml").get("claims", [])}
    assert (
        validate_figure_registry(
            ROOT / "output/figures/figure_registry.json",
            ROOT / "output/figures",
            ROOT / "docs/manuscript",
            project_root=ROOT,
            claim_ids=claim_ids,
        )
        == ()
    )


def test_figure_validator_rejects_unknown_claim_ids(tmp_path: Path) -> None:
    generate_all_figures(tmp_path / "figures", ROOT / "data/argument_graph.yaml")
    registry_path = tmp_path / "figures/figure_registry.json"
    registry = json.loads(registry_path.read_text(encoding="utf-8"))
    registry["fig:fourfold_tetrahedron"]["metadata"]["claim_ids"] = ["does_not_exist_in_any_ledger"]
    registry_path.write_text(json.dumps(registry), encoding="utf-8")
    errors = validate_figure_registry(
        registry_path,
        tmp_path / "figures",
        claim_ids={"perspective_partiality"},
    )
    assert any("fig:fourfold_tetrahedron -> does_not_exist_in_any_ledger" in error for error in errors)
    registry["fig:fourfold_tetrahedron"]["metadata"]["claim_ids"] = "not-a-list"
    registry_path.write_text(json.dumps(registry), encoding="utf-8")
    errors = validate_figure_registry(registry_path, tmp_path / "figures", claim_ids={"perspective_partiality"})
    assert any("claim ids are not a list: fig:fourfold_tetrahedron" in error for error in errors)


def test_figure_validator_allows_absent_synthetic_aggregate_artifact(tmp_path: Path) -> None:
    generate_all_figures(tmp_path / "figures", ROOT / "data/argument_graph.yaml")
    (tmp_path / "figures/fuller_section_aggregate.png").unlink()
    assert validate_figure_registry(tmp_path / "figures/figure_registry.json", tmp_path / "figures") == ()


def test_figures_and_viewer_are_generated(tmp_path: Path) -> None:
    figures = generate_all_figures(tmp_path / "figures", ROOT / "data/argument_graph.yaml")
    assert len(figures) == 14
    assert all(path.exists() and path.stat().st_size > 1000 for path in figures)
    assert figures[-1].name == "fourfold_vision_cover.png"
    assert (tmp_path / "figures/figure_registry.json").exists()
    assert (tmp_path / "figures/visibility_cardinality_sequence.png").exists()
    assert (tmp_path / "figures/synergetics_university_matrix.png").exists()
    assert (tmp_path / "figures/golden_thread_tetrahedron.png").exists()
    registry = json.loads((tmp_path / "figures/figure_registry.json").read_text(encoding="utf-8"))
    aggregate = registry["fig:fuller_section_aggregate"]
    if not (ROOT / "data/fuller_section_manifest.yaml").is_file():
        assert aggregate["metadata"]["synthetic"] is True
        assert aggregate["metadata"]["source_scope"] == "synthetic_fixture"
        assert "Synthetic fixture" in aggregate["metadata"]["alt_text"]
    assert validate_figure_registry(tmp_path / "figures/figure_registry.json", tmp_path / "figures") == ()
    viewer = build_viewer(tmp_path / "web/index.html")
    content = viewer.read_text(encoding="utf-8")
    assert "Quadray basis" in content
    assert "latent faces" in content
    assert "show Quadray axes" in content
    assert "Face coordinates" in content
    assert "Atlas coverage" in content
    assert "1, 2, or 3" in content
    assert "preset-face-on" in content
    assert "preset-edge" in content
    assert "preset-vertex" in content
    assert (tmp_path / "web/fourfold_viewer_model.js").exists()
    assert "aria-live=\"polite\"" in content
    assert "<noscript>" in content


def test_figure_validator_rejects_a_non_png_payload(tmp_path: Path) -> None:
    figures = generate_all_figures(tmp_path / "figures", ROOT / "data/argument_graph.yaml")
    junk = tmp_path / "figures/fourfold_tetrahedron.png"
    junk.write_bytes(b"not-a-png" + b"x" * 5000)
    errors = validate_figure_registry(tmp_path / "figures/figure_registry.json", tmp_path / "figures")
    assert any("not a valid PNG" in error for error in errors)


def test_figure_validator_requires_alt_text_and_accessibility_metadata(tmp_path: Path) -> None:
    generate_all_figures(tmp_path / "figures", ROOT / "data/argument_graph.yaml")
    registry_path = tmp_path / "figures/figure_registry.json"
    registry = json.loads(registry_path.read_text(encoding="utf-8"))
    del registry["fig:fourfold_tetrahedron"]["metadata"]["alt_text"]
    registry["fig:observation_atlas"]["metadata"]["accessibility_note"] = "  "
    registry_path.write_text(json.dumps(registry), encoding="utf-8")
    errors = validate_figure_registry(registry_path, tmp_path / "figures")
    assert "figure has no alt text: fig:fourfold_tetrahedron" in errors
    assert "figure has no accessibility note: fig:observation_atlas" in errors


def test_registry_carries_no_self_asserted_determinism_flag(tmp_path: Path) -> None:
    generate_all_figures(tmp_path / "figures", ROOT / "data/argument_graph.yaml")
    registry = json.loads((tmp_path / "figures/figure_registry.json").read_text(encoding="utf-8"))
    # Pre-fix regression: every record carried metadata.deterministic = True, a
    # circular flag the validator then "checked". It must be gone, and the
    # validator must still pass without depending on it.
    for record in registry.values():
        assert "deterministic" not in record["metadata"]
    assert validate_figure_registry(tmp_path / "figures/figure_registry.json", tmp_path / "figures") == ()


def test_node_viewer_semantics_match_python_fixtures(tmp_path: Path) -> None:
    if shutil.which("node") is None:
        pytest.skip("node not available")
    viewer = build_viewer(tmp_path / "web/index.html")
    script = (
        "const m=require(process.argv[1]); "
        "console.log(JSON.stringify({face:m.presetVisible('face-on').length, "
        "edge:m.presetVisible('edge-oriented').length, "
        "vertex:m.presetVisible('vertex-oriented').length, "
        "atlas:m.atlasCoverage().length, contract:m.contract}));"
    )
    result = subprocess.run(
        ["node", "-e", script, str(viewer.parent / "fourfold_viewer_model.js")],
        capture_output=True,
        text=True,
        check=True,
    )
    document = json.loads(result.stdout)
    assert document["face"] == 1
    assert document["edge"] == 2
    assert document["vertex"] == 3
    assert document["atlas"] == 4
    assert document["contract"]["projection"] == "orthographic"
