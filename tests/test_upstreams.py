from pathlib import Path
import subprocess

from fourfold_vision.models import UpstreamPin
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


def test_local_checkout_verification_rejects_dirty_and_surface_drift(tmp_path: Path) -> None:
    checkout = tmp_path / "checkout"
    checkout.mkdir()
    def run(*args: str) -> None:
        subprocess.run(["git", *args], cwd=checkout, check=True, capture_output=True, text=True)
    run("init", "-q")
    run("config", "user.email", "test@example.com")
    run("config", "user.name", "Test")
    (checkout / "surface.txt").write_text("pinned\n", encoding="utf-8")
    run("add", "surface.txt")
    run("commit", "-qm", "initial")
    commit = subprocess.run(["git", "rev-parse", "HEAD"], cwd=checkout, capture_output=True, text=True, check=True).stdout.strip()
    pin = UpstreamPin("test", "https://example.com/test", commit, "MIT", "public", "surface.txt")
    assert verify_local_checkout(pin, checkout, ("surface.txt",))
    (checkout / "surface.txt").write_text("changed\n", encoding="utf-8")
    assert not verify_local_checkout(pin, checkout, ("surface.txt",))
    run("restore", "surface.txt")
    (checkout / "untracked.json").write_text("{}\n", encoding="utf-8")
    assert not verify_local_checkout(pin, checkout, ("surface.txt",))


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


def test_private_section_verifier_fails_closed_without_authorized_checkout(tmp_path: Path) -> None:
    from fourfold_vision.upstream_analysis import verify_private_fuller_sections

    errors = verify_private_fuller_sections(ROOT, tmp_path / "private")
    assert "private Fuller checkout is unavailable" in errors
