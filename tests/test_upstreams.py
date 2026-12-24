import importlib.util
from pathlib import Path
import subprocess

from fourfold_vision.models import UpstreamPin
from fourfold_vision.upstreams import load_upstream_catalog, verify_local_checkout
from fourfold_vision.upstream_analysis import (
    _surface_report,
    build_upstream_analysis,
    validate_upstream_analysis,
    write_upstream_analysis,
)


ROOT = Path(__file__).resolve().parents[1]


def _load_verify_pins_module():
    spec = importlib.util.spec_from_file_location(
        "verify_upstream_pins", ROOT / "scripts/verify_upstream_pins.py"
    )
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def test_surface_report_does_not_self_match_when_unpinned(tmp_path: Path) -> None:
    checkout = tmp_path / "checkout"
    (checkout / "src").mkdir(parents=True)
    (checkout / "src/module.py").write_text("VALUE = 1\n", encoding="utf-8")
    surface = {"source_paths": ["src/module.py"], "api_symbols": ["VALUE"]}

    report = _surface_report(checkout, surface, revision=None)

    record = report["source_paths"][0]
    assert record["available"] is True
    assert record["sha256"]
    # Pre-fix regression: pinned_sha256 was set to the file's own sha256, making
    # content_matches_pin trivially True. An unpinned surface has no pin.
    assert record["pinned_sha256"] is None
    assert record["content_matches_pin"] is None
    assert report["selected_tree_hashes"]["src/module.py"]["matches"] is None


def test_surface_report_binds_to_a_real_pin_when_pinned(tmp_path: Path) -> None:
    checkout = tmp_path / "checkout"
    checkout.mkdir()

    def run(*args: str) -> None:
        subprocess.run(["git", *args], cwd=checkout, check=True, capture_output=True, text=True)

    run("init", "-q")
    run("config", "user.email", "test@example.com")
    run("config", "user.name", "Test")
    (checkout / "surface.py").write_text("VALUE = 1\n", encoding="utf-8")
    run("add", "surface.py")
    run("commit", "-qm", "pinned")
    commit = subprocess.run(
        ["git", "rev-parse", "HEAD"], cwd=checkout, capture_output=True, text=True, check=True
    ).stdout.strip()
    surface = {"source_paths": ["surface.py"], "api_symbols": ["VALUE"]}

    matched = _surface_report(checkout, surface, revision=commit)
    assert matched["source_paths"][0]["content_matches_pin"] is True

    (checkout / "surface.py").write_text("VALUE = 2\n", encoding="utf-8")
    drifted = _surface_report(checkout, surface, revision=commit)
    assert drifted["source_paths"][0]["content_matches_pin"] is False


def test_verify_remote_pin_does_not_false_flag_a_reachable_non_tip_commit(tmp_path: Path) -> None:
    module = _load_verify_pins_module()
    remote = tmp_path / "remote"
    remote.mkdir()

    def run(*args: str) -> str:
        return subprocess.run(
            ["git", *args], cwd=remote, check=True, capture_output=True, text=True
        ).stdout

    run("init", "-q")
    run("config", "user.email", "test@example.com")
    run("config", "user.name", "Test")
    (remote / "file.txt").write_text("one\n", encoding="utf-8")
    run("add", "file.txt")
    run("commit", "-qm", "one")
    pinned = run("rev-parse", "HEAD").strip()
    (remote / "file.txt").write_text("two\n", encoding="utf-8")
    run("add", "file.txt")
    run("commit", "-qm", "two")

    # `pinned` is now reachable but no longer a ref tip. The previous
    # ls-remote-substring check flagged this as "remote pin not found".
    assert module.verify_remote_pin(str(remote), pinned) is None


def test_verify_remote_pin_flags_an_unreachable_remote(tmp_path: Path) -> None:
    module = _load_verify_pins_module()
    error = module.verify_remote_pin(str(tmp_path / "nonexistent-repo"), "0" * 40)
    assert error is not None
    assert "unreachable" in error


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


def test_upstream_report_names_the_section_manifest_it_read(tmp_path: Path) -> None:
    """A report says which manifest produced its private metadata, so a public build cannot
    present the committed stand-in's numbers as private corpus metadata."""
    from fourfold_vision.evidence import PRIVATE_SECTION_MANIFEST, SYNTHETIC_SECTION_MANIFEST

    report = build_upstream_analysis(ROOT, tmp_path / "empty-cache")
    metadata = report["fuller_private_metadata"]
    assert metadata["manifest_path"] in {PRIVATE_SECTION_MANIFEST, SYNTHETIC_SECTION_MANIFEST}
    assert metadata["synthetic"] is (metadata["manifest_path"] == SYNTHETIC_SECTION_MANIFEST)


def test_upstream_analysis_validator_reports_malformed_payloads(tmp_path: Path) -> None:
    artifact = tmp_path / "artifact.json"
    artifact.write_text("not json", encoding="utf-8")
    assert validate_upstream_analysis(artifact)
    artifact.write_text("[1, 2]", encoding="utf-8")
    assert validate_upstream_analysis(artifact)
    assert validate_upstream_analysis(tmp_path / "missing.json")


def test_upstream_analysis_validator_rejects_non_mapping_sections(tmp_path: Path) -> None:
    import json

    artifact = tmp_path / "artifact.json"
    artifact.write_text(
        json.dumps(
            {
                "summary": [],
                "public_checkouts": [],
                "blake": [],
                "quadmath": {"surface": {"selected_tree_hashes": []}, "execution": []},
                "symergetics": {"surface": {}, "execution": {}},
                "quadcraft": {"surface": {}, "execution": {}},
                "fuller_private_metadata": [],
            }
        ),
        encoding="utf-8",
    )
    errors = validate_upstream_analysis(artifact)
    assert any("summary must be a mapping" in error for error in errors)
    assert any("public checkouts must be a mapping" in error for error in errors)
    assert any("quadmath selected surface does not match" in error for error in errors)

    artifact.write_text(json.dumps({"public_checkouts": {"blake": []}}), encoding="utf-8")
    assert any("checkout entry is not a mapping: blake" in error for error in validate_upstream_analysis(artifact))


def test_upstream_analysis_validator_rejects_degraded_reports(tmp_path: Path) -> None:
    import json

    from fourfold_vision.manuscript_variables import REQUIRED_SUMMARY_KEYS

    summary = {key: 0 for key in REQUIRED_SUMMARY_KEYS}
    summary["synergetics_volume_ratio"] = "unavailable"
    document = {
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
    artifact = tmp_path / "analysis.json"
    artifact.write_text(json.dumps(document), encoding="utf-8")

    errors = validate_upstream_analysis(artifact)
    assert any("blake surface has no selected tree hashes" in error for error in errors)
    assert any("quadmath surface has no selected source paths" in error for error in errors)
    assert any("quadmath adapter did not execute" in error for error in errors)
    assert any("unavailable synergetics volume ratio" in error for error in errors)
    assert any("no executed quadcraft checks" in error for error in errors)

    summary["upstream_pin_mismatches"] = "bad"
    artifact.write_text(json.dumps(document), encoding="utf-8")
    errors = validate_upstream_analysis(artifact)
    assert any("not an integer: upstream_pin_mismatches" in error for error in errors)

    document["schema_version"] = 1
    artifact.write_text(json.dumps(document), encoding="utf-8")
    errors = validate_upstream_analysis(artifact)
    assert any("schema_version must be 2" in error for error in errors)
