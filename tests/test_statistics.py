from fractions import Fraction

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
