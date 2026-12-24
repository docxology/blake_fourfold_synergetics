from fractions import Fraction
import json

import pytest

from fourfold_vision.statistics import (
    VisibilityStatistics,
    compute_visibility_statistics,
    fibonacci_camera_directions,
    validate_visibility_statistics,
    write_visibility_statistics,
)


def test_camera_sampling_and_visibility_statistics_are_deterministic(tmp_path) -> None:
    first = fibonacci_camera_directions(120)
    second = fibonacci_camera_directions(120)
    assert first == second
    assert all(abs(sum(component * component for component in direction) - 1.0) < 1e-12 for direction in first)
    statistics = compute_visibility_statistics(samples=120)
    assert sum(statistics.distribution.values()) == 120
    assert statistics.distribution[4] == 0
    assert statistics.distribution[0] == 0
    assert statistics.allowed_cardinalities == (1, 2, 3)
    assert statistics.camera_domain == "strictly_exterior_remote_sphere"
    assert 1.9 < float(statistics.mean_visible_faces) < 2.1
    assert 0.475 < float(statistics.mean_observability) < 0.525
    output = write_visibility_statistics(tmp_path / "visibility.json", samples=120)
    assert validate_visibility_statistics(output) == ()


def test_visibility_statistics_reject_malformed_counts() -> None:
    with pytest.raises(ValueError):
        fibonacci_camera_directions(0)
    with pytest.raises(ValueError):
        VisibilityStatistics(2, ((1, 1),), Fraction(1))
    invalid = [
        dict(samples=0, counts=((1, 0),), mean_visible_faces=Fraction(0)),
        dict(samples=1, counts=((2, 1), (1, 0)), mean_visible_faces=Fraction(2)),
        dict(samples=1, counts=((1, -1), (2, 2)), mean_visible_faces=Fraction(1)),
        dict(samples=1, counts=((1, 1),), mean_visible_faces=Fraction(5)),
        dict(samples=1, counts=((1, 1),), mean_visible_faces=Fraction(1), method=""),
        dict(samples=1, counts=((1, 1),), mean_visible_faces=Fraction(1), allowed_cardinalities=(2, 1)),
        dict(samples=1, counts=((1, 1),), mean_visible_faces=Fraction(1), allowed_cardinalities=()),
        dict(samples=1, counts=((1, 1),), mean_visible_faces=Fraction(1), camera_domain=""),
        dict(samples=1, counts=((1, 1),), mean_visible_faces=Fraction(1), camera_center=(0, 0)),
        dict(samples=1, counts=((1, 1),), mean_visible_faces=Fraction(1), camera_radius=0),
        dict(samples=1, counts=((1, 1),), mean_visible_faces=Fraction(1), model_signature="bad"),
        dict(samples=1, counts=((1, 1),), mean_visible_faces=Fraction(1), generation_fingerprint="bad"),
    ]
    for kwargs in invalid:
        with pytest.raises(ValueError):
            VisibilityStatistics(**kwargs)
    with pytest.raises(ValueError):
        fibonacci_camera_directions(True)
    with pytest.raises(ValueError):
        fibonacci_camera_directions(1.5)


def test_statistics_validator_rejects_unreadable_and_semantically_stale_documents(tmp_path) -> None:
    assert validate_visibility_statistics(tmp_path / "missing.json")
    invalid = tmp_path / "invalid.json"
    invalid.write_text("not json", encoding="utf-8")
    assert validate_visibility_statistics(invalid)
    invalid.write_text("[1, 2]", encoding="utf-8")
    assert validate_visibility_statistics(invalid)
    invalid.write_text('{"schema_version": 2, "counts": ["bad"]}', encoding="utf-8")
    assert validate_visibility_statistics(invalid)
    output = write_visibility_statistics(tmp_path / "valid.json", samples=30)
    document = json.loads(output.read_text())
    document["schema_version"] = 1
    document["mean_observability"] = "wrong"
    document["interpretive_status"] = "psychology"
    document["allowed_cardinalities"] = [1]
    document["camera_domain"] = "interior"
    output.write_text(json.dumps(document), encoding="utf-8")
    errors = validate_visibility_statistics(output)
    assert any("schema_version 2" in error for error in errors)
    assert any("formal_diagnostic_only" in error for error in errors)


def test_statistics_are_model_aware_and_forgery_resistant(tmp_path) -> None:
    from fourfold_vision.geometry import BASIS, TetrahedronModel

    offset = (Fraction(31), Fraction(-11), Fraction(7))
    model = TetrahedronModel(
        vertices=tuple(tuple(5 * vertex[i] + offset[i] for i in range(3)) for vertex in BASIS)
    )
    output = write_visibility_statistics(tmp_path / "translated.json", samples=120, model=model)
    document = json.loads(output.read_text())
    assert tuple(document["camera_center"]) == tuple(float(value) for value in model.centroid)
    assert document["model_signature"] == model.signature
    assert validate_visibility_statistics(output) == ()
    document["counts"]["2"] += 1
    output.write_text(json.dumps(document), encoding="utf-8")
    assert validate_visibility_statistics(output)
