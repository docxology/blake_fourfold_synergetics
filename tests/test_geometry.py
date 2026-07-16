from dataclasses import replace
from fractions import Fraction

import pytest

from fourfold_vision.geometry import (
    BASIS,
    FACE_VERTICES,
    QuadrayPoint,
    TetrahedronModel,
    build_fourfold_atlas,
    canonical_visibility_cases,
    compute_atlas_coverage,
    compute_frame_observability,
    compute_observability,
    project_tetrahedron,
    tetrahedron_edges,
    validate_observation_frame,
    verify_geometry_invariants,
)


def test_quadray_round_trip_and_normalization() -> None:
    point = QuadrayPoint.from_numbers((Fraction(3), Fraction(1), Fraction(2), Fraction(4)))
    cartesian = point.to_cartesian()
    reconstructed = QuadrayPoint.from_cartesian(cartesian)
    assert reconstructed.to_cartesian() == cartesian
    assert point.normalize().coordinates == (Fraction(2), Fraction(0), Fraction(1), Fraction(3))
    assert QuadrayPoint.from_numbers((1, 2, 3, 4)).to_float() == (1.0, 2.0, 3.0, 4.0)
    assert QuadrayPoint.from_numbers((0.1, 0, 0, 0)).coordinates[0] == Fraction(1, 10)


def test_quadray_validates_four_components() -> None:
    with pytest.raises(ValueError):
        QuadrayPoint.from_numbers((1, 2, 3))
    with pytest.raises(ValueError):
        QuadrayPoint((Fraction(1), Fraction(2), Fraction(3)))  # type: ignore[arg-type]


def test_tetrahedron_geometry_and_visibility() -> None:
    model = TetrahedronModel()
    assert len(FACE_VERTICES) == 4
    assert model.volume() == Fraction(8, 3)
    assert len(model.face_normal(0)) == 3
    assert 1 <= len(model.visible_faces((3.0, 2.0, 4.0))) <= 3
    assert len(tetrahedron_edges(model)) == 6
    with pytest.raises(ValueError):
        model.visible_faces((0.0, 0.0, 0.0))
    with pytest.raises(ValueError):
        model.face_normal(4)
    with pytest.raises(ValueError):
        TetrahedronModel(vertices=((0, 0, 0),) * 4)


def test_canonical_visibility_cases_cover_one_two_three_faces() -> None:
    model = TetrahedronModel()
    cases = canonical_visibility_cases(model)
    assert tuple(cases) == ("face-on (1)", "edge-oriented (2)", "vertex-oriented (3)")
    assert tuple(frame.cardinality for frame in cases.values()) == (1, 2, 3)
    assert all(model.is_exterior_camera(frame.camera) for frame in cases.values())
    assert model.is_exterior_camera((0.0, 0.0, 0.0)) is False
    with pytest.raises(ValueError):
        model.visible_faces((0.0, 0.0, 0.0))


def test_visibility_and_projection_are_centroid_aware_for_translated_tetrahedron() -> None:
    offset = (Fraction(17), Fraction(-9), Fraction(23))
    vertices = tuple(tuple(vertex[index] + offset[index] for index in range(3)) for vertex in BASIS)
    model = TetrahedronModel(vertices=vertices)
    camera = tuple(float(value) + 100.0 for value in model.centroid)
    frame = project_tetrahedron(model, camera)
    assert 1 <= frame.cardinality <= 3
    assert model.is_exterior_camera(camera)
    assert len(frame.projected_vertices) == 4


def test_projection_and_complete_atlas() -> None:
    model = TetrahedronModel()
    frame = project_tetrahedron(model, (3.0, 2.0, 4.0))
    assert len(frame.projected_vertices) == 4
    assert set(frame.visible_faces).isdisjoint(frame.latent_faces)
    assert frame.observability <= 0.75
    assert compute_observability(frame) == frame.observability
    assert compute_observability((0, 1)) == 0.5
    with pytest.raises(ValueError):
        compute_observability((0, 0, 1))
    with pytest.raises(ValueError):
        compute_observability((4,))
    atlas = build_fourfold_atlas(model)
    assert atlas.complete
    assert len(atlas.frames) == 4
    report = verify_geometry_invariants(model, atlas)
    assert report.passed
    assert all(report.checks.values())
    assert atlas.reconstructed_atlas_state == (0, 1, 2, 3)
    assert atlas.observability == 1.0
    assert compute_atlas_coverage(atlas) == 1.0
    with pytest.raises(ValueError):
        compute_frame_observability((0, 1, 2, 3))
    with pytest.raises(ValueError):
        compute_atlas_coverage((0, 1, 2, 3, 4))
    with pytest.raises(ValueError):
        build_fourfold_atlas(cameras=((3.0, 2.0, 4.0),), require_complete=True)


def test_custom_atlas_can_fail_coverage_without_false_visibility() -> None:
    atlas = build_fourfold_atlas(cameras=((3.0, 2.0, 4.0),))
    report = verify_geometry_invariants(atlas=atlas)
    assert not report.passed
    assert "atlas_covers_all_faces" in report.errors
    assert "perspective_is_partial" not in report.errors
    empty = build_fourfold_atlas(cameras=())
    assert empty.observed_faces == ()
    assert not empty.complete
    with pytest.raises(ValueError):
        build_fourfold_atlas(cameras=(), require_complete=True)


def test_geometry_verifier_rejects_forged_interior_and_mismatched_frames() -> None:
    from fourfold_vision.models import FourfoldAtlas, ObservationFrame

    forged = ObservationFrame(
        camera=(0.0, 0.0, 0.0),
        projected_vertices=((0.0, 0.0),) * 4,
        visible_faces=(0,),
        latent_faces=(1, 2, 3),
    )
    report = verify_geometry_invariants(atlas=FourfoldAtlas((forged,), (0,)))
    assert not report.passed
    assert "frames_match_model_visibility" in report.errors
    face_frame = canonical_visibility_cases()["face-on (1)"]
    mismatched = replace(face_frame, visible_faces=(1,), latent_faces=(0, 2, 3))
    report = verify_geometry_invariants(atlas=FourfoldAtlas((mismatched,), (1,)))
    assert "frames_match_model_visibility" in report.errors
    assert validate_observation_frame(TetrahedronModel(), mismatched)


def test_hull_boundary_and_arbitrary_rational_models_are_not_observations() -> None:
    model = TetrahedronModel(vertices=((0, 0, 0), (2, 0, 0), (0, 3, 0), (1, 1, 4)))
    hull_camera = model.face_centroid(0)
    assert not model.is_exterior_camera(tuple(float(value) for value in hull_camera))
    with pytest.raises(ValueError):
        model.visible_faces(tuple(float(value) for value in hull_camera))
    cases = canonical_visibility_cases(model)
    assert tuple(frame.cardinality for frame in cases.values()) == (1, 2, 3)
    translated = TetrahedronModel(
        vertices=tuple(tuple(3 * vertex[i] + (17, -9, 23)[i] for i in range(3)) for vertex in model.vertices)
    )
    assert tuple(frame.cardinality for frame in canonical_visibility_cases(translated).values()) == (1, 2, 3)


def test_orthographic_and_perspective_classification_share_convex_visibility() -> None:
    model = TetrahedronModel()
    orthographic = project_tetrahedron(model, (30.0, 20.0, 40.0), projection_type="orthographic")
    perspective = project_tetrahedron(model, (30.0, 20.0, 40.0), projection_type="perspective", focal_length=2.0)
    assert orthographic.visible_faces == perspective.visible_faces
    assert perspective.projection_type == "perspective"
    assert perspective.model_signature == model.signature
    with pytest.raises(ValueError):
        project_tetrahedron(model, (30.0, 20.0, 40.0), projection_type="perspective", focal_length=0)


def test_frame_validation_rejects_tampered_camera_metadata() -> None:
    model = TetrahedronModel()
    frame = project_tetrahedron(model, (30.0, 20.0, 40.0))
    parameters = tuple(
        (name, 999.0 if name == "camera_x" else value)
        for name, value in frame.projection_parameters
    )
    errors = validate_observation_frame(model, replace(frame, projection_parameters=parameters))
    assert "frame camera_x does not match the stored camera" in errors
