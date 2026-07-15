import pytest

from fourfold_vision.models import EpistemicStatus, FourfoldAtlas, FourfoldState, ObservationFrame


def test_fourfold_state_requires_exact_mapping_and_sources() -> None:
    state = FourfoldState(
        channels={"vision": 1, "imagination": 2, "relation": 3, "totality": 4},
        semantic_map={"vision": "v", "imagination": "i", "relation": "r", "totality": "t"},
        source_keys=("mathartblake2024",),
    )
    assert state.status is EpistemicStatus.INTERPRETIVE
    with pytest.raises(ValueError):
        FourfoldState({"one": 1}, {"one": "x"}, ("source",))
    with pytest.raises(ValueError):
        FourfoldState({"a": 1, "b": 2, "c": 3, "d": 4}, {"a": "a", "b": "b", "c": "c", "d": "d"}, ())
    with pytest.raises(ValueError):
        FourfoldState({"a": float("nan"), "b": 2, "c": 3, "d": 4}, {"a": "a", "b": "b", "c": "c", "d": "d"}, ("source",))


def test_observation_contracts_partition_faces() -> None:
    frame = ObservationFrame((1.0, 2.0, 3.0), ((0.0, 0.0),) * 4, (0, 2), (1, 3))
    assert frame.observability == 0.5
    assert frame.cardinality == 2
    with pytest.raises(ValueError):
        ObservationFrame((1.0, 2.0, 3.0), ((0.0, 0.0),) * 3, (0,), (1, 2, 3))
    with pytest.raises(ValueError):
        ObservationFrame((1.0, 2.0, 3.0), ((0.0, 0.0),) * 4, (0,), (0, 1, 2))
    with pytest.raises(ValueError):
        ObservationFrame((1.0, 2.0, 3.0), ((0.0, 0.0),) * 4, (0, 0), (1, 2, 3))
    with pytest.raises(ValueError):
        ObservationFrame((1.0, 2.0, 3.0), ((0.0, 0.0),) * 4, (0, 1, 2, 3), ())
    with pytest.raises(ValueError):
        ObservationFrame((1.0, 2.0), ((0.0, 0.0),) * 4, (0,), (1, 2, 3))  # type: ignore[arg-type]
    atlas = FourfoldAtlas((frame,), (0, 2))
    assert not atlas.complete
    with pytest.raises(ValueError):
        FourfoldAtlas((frame,), (0, 1, 2, 3))
    with pytest.raises(ValueError):
        FourfoldAtlas((frame,), (2, 0))
