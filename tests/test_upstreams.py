from pathlib import Path

from fourfold_vision.upstreams import load_upstream_catalog, verify_local_checkout
from fourfold_vision.upstream_analysis import build_upstream_analysis, validate_upstream_analysis, write_upstream_analysis


ROOT = Path(__file__).resolve().parents[1]


def test_upstream_catalog_has_public_and_private_pins() -> None:
    pins = load_upstream_catalog(ROOT / "data/upstream_manifest.yaml")
    assert {pin.source_scope for pin in pins} == {"public", "private"}
    assert all(len(pin.commit) == 40 for pin in pins)


def test_unchecked_out_path_fails_closed() -> None:
    pin = load_upstream_catalog(ROOT / "data/upstream_manifest.yaml")[0]
    assert not verify_local_checkout(pin, ROOT / "does-not-exist")


def test_upstream_analysis_executes_real_public_surfaces(tmp_path: Path) -> None:
    report = build_upstream_analysis(ROOT)
    assert report["summary"]["upstream_surfaces"] == 5
    assert report["blake"]["target_count"] >= 100
    assert report["quadmath"]["execution"]["integer_tetra_volume"] == 1
    assert report["quadmath"]["execution"]["cartesian_round_trip"] is True
    assert report["symergetics"]["execution"]["volume_ratios"] == {
        "tetrahedron": 1,
        "octahedron": 4,
        "cuboctahedron": 20,
    }
    assert report["quadcraft"]["execution"]["all_passed"] is True
    assert all(record["pin_matches"] is True for record in report["public_checkouts"].values())
    assert report["summary"]["upstream_pin_mismatches"] == 0
    assert report["summary"]["missing_surface_symbols"] == 0
    assert report["summary"]["surface_checksums"] >= 10
    assert report["fuller_private_metadata"]["section_count"] == 14
    output = write_upstream_analysis(ROOT, tmp_path / "analysis.json")
    assert output.exists()
    assert validate_upstream_analysis(output) == ()


def test_upstream_analysis_is_graceful_without_cache(tmp_path: Path) -> None:
    report = build_upstream_analysis(ROOT, tmp_path / "empty-cache")
    assert report["blake"]["available"] is False
    assert report["quadmath"]["execution"]["executed"] is False
    assert report["symergetics"]["execution"]["executed"] is False
    assert report["quadcraft"]["execution"]["executed"] is False
    assert report["summary"]["fuller_sections"] == 14
