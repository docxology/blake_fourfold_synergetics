"""Exact Quadray helpers and partial-observation geometry."""

from __future__ import annotations

from dataclasses import dataclass
from fractions import Fraction
import hashlib
from itertools import combinations
from math import isfinite, sqrt
from typing import Iterable, Mapping, Sequence

from .models import FourfoldAtlas, InvariantReport, ObservationFrame

Vector3 = tuple[float, float, float]
ExactVector3 = tuple[Fraction, Fraction, Fraction]

# The four tetrahedral basis vectors used by the project. They are intentionally
# unnormalised: exact integer arithmetic makes the coordinate invariants clear.
BASIS: tuple[ExactVector3, ...] = (
    (Fraction(1), Fraction(1), Fraction(1)),
    (Fraction(1), Fraction(-1), Fraction(-1)),
    (Fraction(-1), Fraction(1), Fraction(-1)),
    (Fraction(-1), Fraction(-1), Fraction(1)),
)
FACE_VERTICES: tuple[tuple[int, int, int], ...] = tuple(
    tuple(index for index in range(4) if index != omitted) for omitted in range(4)
)


def _as_fraction(value: int | float | Fraction) -> Fraction:
    """Convert decimal floats through their printed value, not binary residue."""

    if isinstance(value, Fraction):
        return value
    if isinstance(value, float):
        return Fraction(str(value))
    return Fraction(value)


def _validate_vector3(point: Sequence[object], label: str) -> None:
    if len(point) != 3 or any(not isinstance(value, (int, float)) or not isfinite(float(value)) for value in point):
        raise ValueError(f"{label} requires exactly three components")


def _validate_face_index(face_index: int) -> None:
    if isinstance(face_index, bool) or not isinstance(face_index, int) or face_index not in range(4):
        raise ValueError("face index must be in the range 0..3")


def _add(a: Vector3, b: Vector3) -> Vector3:
    return (a[0] + b[0], a[1] + b[1], a[2] + b[2])


def _sub(a: Vector3, b: Vector3) -> Vector3:
    return (a[0] - b[0], a[1] - b[1], a[2] - b[2])


def _scale(a: Vector3, value: float) -> Vector3:
    return (a[0] * value, a[1] * value, a[2] * value)


def _dot(a: Vector3, b: Vector3) -> float:
    return a[0] * b[0] + a[1] * b[1] + a[2] * b[2]


def _cross(a: Vector3, b: Vector3) -> Vector3:
    return (
        a[1] * b[2] - a[2] * b[1],
        a[2] * b[0] - a[0] * b[2],
        a[0] * b[1] - a[1] * b[0],
    )


def _norm(a: Vector3) -> float:
    return sqrt(_dot(a, a))


def _unit(a: Vector3) -> Vector3:
    length = _norm(a)
    if length == 0:
        raise ValueError("zero vector has no unit direction")
    return _scale(a, 1.0 / length)


@dataclass(frozen=True)
class QuadrayPoint:
    """A four-component Quadray point with exact rational coordinates.

    Adding the same constant to all four components leaves the Cartesian point
    unchanged because the four basis vectors sum to zero. ``normalize`` chooses
    the representative whose minimum component is zero.
    """

    coordinates: tuple[Fraction, Fraction, Fraction, Fraction]

    def __post_init__(self) -> None:
        if len(self.coordinates) != 4:
            raise ValueError("Quadray coordinates require four components")
        try:
            normalized = tuple(_as_fraction(value) for value in self.coordinates)
        except (TypeError, ValueError, ZeroDivisionError) as error:
            raise ValueError("Quadray coordinates must be finite rational-compatible values") from error
        object.__setattr__(self, "coordinates", normalized)

    @classmethod
    def from_numbers(cls, values: Iterable[int | float | Fraction]) -> "QuadrayPoint":
        values = tuple(values)
        if len(values) != 4:
            raise ValueError("Quadray coordinates require four components")
        return cls(tuple(_as_fraction(value) for value in values))  # type: ignore[arg-type]

    @classmethod
    def from_cartesian(cls, point: Iterable[int | float | Fraction]) -> "QuadrayPoint":
        x, y, z = tuple(point)
        values = tuple(_as_fraction(value) for value in (x, y, z))
        x, y, z = values
        return cls(((x + y + z) / 4, (x - y - z) / 4, (-x + y - z) / 4, (-x - y + z) / 4))

    def to_cartesian(self) -> ExactVector3:
        return tuple(
            sum(self.coordinates[index] * BASIS[index][axis] for index in range(4))
            for axis in range(3)
        )  # type: ignore[return-value]

    def normalize(self) -> "QuadrayPoint":
        minimum = min(self.coordinates)
        return QuadrayPoint(tuple(value - minimum for value in self.coordinates))

    def to_float(self) -> tuple[float, float, float, float]:
        return tuple(float(value) for value in self.coordinates)  # type: ignore[return-value]


@dataclass(frozen=True)
class TetrahedronModel:
    """A tetrahedron whose vertices default to the four Quadray basis vectors."""

    vertices: tuple[ExactVector3, ...] = BASIS

    def __post_init__(self) -> None:
        if len(self.vertices) != 4:
            raise ValueError("a tetrahedron requires exactly four vertices")
        if any(len(vertex) != 3 for vertex in self.vertices):
            raise ValueError("tetrahedron vertices require exactly three components")
        try:
            normalized = tuple(
                tuple(_as_fraction(value) for value in vertex) for vertex in self.vertices
            )
        except (TypeError, ValueError, ZeroDivisionError) as error:
            raise ValueError("tetrahedron vertices must be rational-compatible values") from error
        object.__setattr__(self, "vertices", normalized)
        if self.volume() == 0:
            raise ValueError("tetrahedron vertices must be non-coplanar")

    def face_centroid(self, face_index: int) -> ExactVector3:
        _validate_face_index(face_index)
        indices = FACE_VERTICES[face_index]
        return tuple(sum(self.vertices[index][axis] for index in indices) / 3 for axis in range(3))  # type: ignore[return-value]

    @property
    def centroid(self) -> ExactVector3:
        """Return the exact arithmetic centroid of the four vertices."""

        return tuple(sum(vertex[axis] for vertex in self.vertices) / 4 for axis in range(3))  # type: ignore[return-value]

    @property
    def signature(self) -> str:
        """Return a stable digest for the exact vertex model."""

        payload = repr(self.vertices).encode("utf-8")
        return hashlib.sha256(payload).hexdigest()

    @property
    def extent(self) -> float:
        """Return the greatest vertex distance from the exact centroid."""

        center = tuple(float(value) for value in self.centroid)
        return max(_norm(_sub(tuple(float(value) for value in vertex), center)) for vertex in self.vertices)

    def volume(self) -> Fraction:
        a, b, c, d = self.vertices
        ab = tuple(b[i] - a[i] for i in range(3))
        ac = tuple(c[i] - a[i] for i in range(3))
        ad = tuple(d[i] - a[i] for i in range(3))
        cross = (
            ab[1] * ac[2] - ab[2] * ac[1],
            ab[2] * ac[0] - ab[0] * ac[2],
            ab[0] * ac[1] - ab[1] * ac[0],
        )
        determinant = cross[0] * ad[0] + cross[1] * ad[1] + cross[2] * ad[2]
        return abs(determinant) / 6

    def face_normal(self, face_index: int) -> Vector3:
        _validate_face_index(face_index)
        i, j, k = FACE_VERTICES[face_index]
        a = tuple(float(v) for v in self.vertices[i])
        b = tuple(float(v) for v in self.vertices[j])
        c = tuple(float(v) for v in self.vertices[k])
        centroid = tuple(float(v) for v in self.face_centroid(face_index))
        opposite = tuple(float(v) for v in self.vertices[face_index])
        normal = _cross(_sub(b, a), _sub(c, a))
        # The omitted vertex is inside the tetrahedron; outward points away.
        if _dot(normal, _sub(opposite, centroid)) > 0:
            normal = _scale(normal, -1.0)
        return _unit(normal)

    def _signed_face_distances(self, camera: Vector3) -> tuple[float, ...]:
        """Return outward-oriented signed face-plane distances."""

        return tuple(
            _dot(
                self.face_normal(face_index),
                _sub(camera, tuple(float(value) for value in self.face_centroid(face_index))),
            )
            for face_index in range(4)
        )

    def is_exterior_camera(self, camera: Vector3, tolerance: float = 1e-10) -> bool:
        """Return whether ``camera`` lies strictly outside the tetrahedron.

        Interior points and points on the closed tetrahedral hull are not
        admissible observation locations.  A point outside a supporting face
        can still have a zero distance to another face plane; the strict test
        therefore requires only one positive outward distance.
        """

        _validate_vector3(camera, "camera")
        distances = self._signed_face_distances(camera)
        return any(distance > tolerance for distance in distances)

    def visible_faces(self, camera: Vector3) -> tuple[int, ...]:
        _validate_vector3(camera, "camera")
        if not self.is_exterior_camera(camera):
            raise ValueError("camera must lie strictly outside the tetrahedron")
        visible = []
        for face_index, distance in enumerate(self._signed_face_distances(camera)):
            if distance > 1e-10:
                visible.append(face_index)
        result = tuple(visible)
        if not 1 <= len(result) <= 3:
            raise ValueError("an exterior tetrahedral observation must expose one, two, or three faces")
        return result


def _projection_basis(camera: Vector3, target: Vector3) -> tuple[Vector3, Vector3]:
    view = _unit(_sub(camera, target))
    up = (0.0, 0.0, 1.0)
    if abs(_dot(view, up)) > 0.92:
        up = (0.0, 1.0, 0.0)
    right = _unit(_cross(up, view))
    screen_up = _unit(_cross(view, right))
    return right, screen_up


def project_tetrahedron(
    model: TetrahedronModel,
    camera: Vector3,
    projection_type: str = "orthographic",
    focal_length: float = 1.0,
) -> ObservationFrame:
    """Project vertices and classify visible/latent faces.

    Orthographic projection is the publication default. Perspective projection
    uses a pinhole camera aimed at the model centroid; both projection modes
    share the same convex face classifier.
    """

    _validate_vector3(camera, "camera")
    if projection_type not in {"orthographic", "perspective"}:
        raise ValueError("projection_type must be orthographic or perspective")
    if projection_type == "perspective" and (focal_length <= 0 or not isfinite(float(focal_length))):
        raise ValueError("perspective focal_length must be finite and positive")
    visible = model.visible_faces(camera)
    target = tuple(float(value) for value in model.centroid)
    right, screen_up = _projection_basis(camera, target)
    view_direction = _unit(_sub(target, tuple(float(value) for value in camera)))
    projected_points: list[tuple[float, float]] = []
    for vertex in model.vertices:
        point = tuple(float(v) for v in vertex)
        if projection_type == "orthographic":
            delta = _sub(point, target)
            projected_points.append((_dot(delta, right), _dot(delta, screen_up)))
        else:
            delta = _sub(point, tuple(float(value) for value in camera))
            depth = _dot(delta, view_direction)
            if depth <= 1e-12:
                raise ValueError("perspective camera must see every model vertex in front of the pinhole")
            projected_points.append(
                (_dot(delta, right) * float(focal_length) / depth,
                 _dot(delta, screen_up) * float(focal_length) / depth)
            )
    projected = tuple(projected_points)
    latent = tuple(index for index in range(4) if index not in visible)
    parameters = (
        ("camera_x", float(camera[0])),
        ("camera_y", float(camera[1])),
        ("camera_z", float(camera[2])),
        ("focal_length", float(focal_length)),
    )
    return ObservationFrame(
        tuple(float(value) for value in camera),
        projected,
        visible,
        latent,
        projection_type=projection_type,
        projection_parameters=parameters,
        target=target,
        model_signature=model.signature,
    )


def canonical_visibility_cases(
    model: TetrahedronModel | None = None,
) -> Mapping[str, ObservationFrame]:
    """Return deterministic one-, two-, and three-face exterior observations."""

    model = model or TetrahedronModel()
    center = tuple(float(value) for value in model.centroid)
    normals = tuple(model.face_normal(index) for index in range(4))

    def exterior_along(direction: Vector3) -> Vector3:
        return _add(center, _scale(_unit(direction), 100.0))

    face_on_camera = _add(
        tuple(float(value) for value in model.face_centroid(0)),
        _scale(normals[0], 100.0),
    )
    edge_on_camera = exterior_along(_add(normals[1], normals[2]))
    vertex_on_camera = exterior_along(_sub(tuple(float(value) for value in model.vertices[0]), center))
    cases = {
        "face-on (1)": project_tetrahedron(model, face_on_camera),
        "edge-oriented (2)": project_tetrahedron(model, edge_on_camera),
        "vertex-oriented (3)": project_tetrahedron(model, vertex_on_camera),
    }
    expected = {"face-on (1)": 1, "edge-oriented (2)": 2, "vertex-oriented (3)": 3}
    if any(frame.cardinality != expected[label] for label, frame in cases.items()):
        raise ValueError("canonical visibility cases do not realize cardinalities 1, 2, and 3")
    return cases


def validate_observation_frame(model: TetrahedronModel, frame: ObservationFrame) -> tuple[str, ...]:
    """Validate that a frame is a faithful observation of ``model``."""

    errors: list[str] = []
    try:
        expected = model.visible_faces(frame.camera)
    except ValueError as error:
        errors.append(f"camera is not a valid exterior observation: {error}")
    else:
        if frame.visible_faces != expected:
            errors.append(f"frame visible faces {frame.visible_faces} do not match model {expected}")
    expected_target = tuple(float(value) for value in model.centroid)
    if tuple(float(value) for value in frame.target) != expected_target:
        errors.append("frame target does not match model centroid")
    if frame.model_signature and frame.model_signature != model.signature:
        errors.append("frame model signature does not match model vertices")
    parameter_map = dict(frame.projection_parameters)
    for name, expected_camera_value in zip(("camera_x", "camera_y", "camera_z"), frame.camera):
        supplied_camera_value = parameter_map.get(name)
        if supplied_camera_value is not None and abs(float(supplied_camera_value) - expected_camera_value) > 1e-12:
            errors.append(f"frame {name} does not match the stored camera")
    expected_focal = float(parameter_map.get("focal_length", 1.0))
    try:
        expected_frame = project_tetrahedron(
            model,
            frame.camera,
            projection_type=frame.projection_type,
            focal_length=expected_focal,
        )
    except (ValueError, ZeroDivisionError) as error:
        errors.append(f"frame projection cannot be recomputed: {error}")
    else:
        if any(
            abs(actual[axis] - expected[axis]) > 1e-9
            for actual, expected in zip(frame.projected_vertices, expected_frame.projected_vertices)
            for axis in range(2)
        ):
            errors.append("frame projected vertices do not match the supplied model and projection")
        if frame.projection_type != expected_frame.projection_type:
            errors.append("frame projection type is not reproducible")
    return tuple(errors)


def compute_frame_observability(frame_or_faces: ObservationFrame | Iterable[int]) -> float:
    """Return the fraction of four faces represented by one partial frame."""

    if isinstance(frame_or_faces, ObservationFrame):
        return frame_or_faces.observability
    supplied = tuple(frame_or_faces)
    faces = tuple(sorted(supplied))
    for face in faces:
        _validate_face_index(face)
    if len(set(faces)) != len(faces):
        raise ValueError("a frame face list must be duplicate-free")
    if not 1 <= len(faces) <= 3:
        raise ValueError("a frame must represent one, two, or three faces")
    return len(faces) / 4.0


def compute_atlas_coverage(atlas_or_faces: FourfoldAtlas | Iterable[int]) -> float:
    """Return the fraction of four faces covered by an atlas union."""

    faces = atlas_or_faces.observed_faces if isinstance(atlas_or_faces, FourfoldAtlas) else tuple(sorted(set(atlas_or_faces)))
    for face in faces:
        _validate_face_index(face)
    return len(faces) / 4.0


def compute_observability(frame_or_faces: ObservationFrame | Iterable[int]) -> float:
    """Compatibility wrapper for strict frame-level observability."""

    return compute_frame_observability(frame_or_faces)


def build_fourfold_atlas(
    model: TetrahedronModel | None = None,
    cameras: Sequence[Vector3] | None = None,
    require_complete: bool = False,
) -> FourfoldAtlas:
    """Build a deterministic set of partial views whose union covers all faces."""

    model = model or TetrahedronModel()
    if cameras is None:
        cameras = ((3.0, 2.0, 4.0), (-3.0, -2.0, 4.0), (3.0, -3.0, -4.0), (-3.0, 3.0, -4.0))
    frames = tuple(project_tetrahedron(model, camera) for camera in cameras)
    observed = tuple(sorted({face for frame in frames for face in frame.visible_faces}))
    atlas = FourfoldAtlas(frames=frames, observed_faces=observed)
    if require_complete and not atlas.complete:
        raise ValueError("requested complete atlas does not cover all four faces")
    return atlas


def verify_geometry_invariants(
    model: TetrahedronModel | None = None, atlas: FourfoldAtlas | None = None
) -> InvariantReport:
    """Check the claims used by the manuscript's geometry figures."""

    model = model or TetrahedronModel()
    atlas = atlas or build_fourfold_atlas(model)
    errors: list[str] = []
    checks = {
        "four_vertices": len(model.vertices) == 4,
        "four_faces": len(FACE_VERTICES) == 4,
        "positive_volume": model.volume() > 0,
        "frame_cardinality_is_1_2_or_3": all(1 <= len(frame.visible_faces) <= 3 for frame in atlas.frames),
        "no_frame_has_four_faces": all(len(frame.visible_faces) != 4 for frame in atlas.frames),
        "frames_match_model_visibility": all(not validate_observation_frame(model, frame) for frame in atlas.frames),
        "atlas_covers_all_faces": atlas.complete,
    }
    for name, passed in checks.items():
        if not passed:
            errors.append(name)
    return InvariantReport(not errors, checks, tuple(errors))


def tetrahedron_edges(model: TetrahedronModel | None = None) -> tuple[tuple[Vector3, Vector3], ...]:
    """Return edges as float vectors for plotting and browser export."""

    model = model or TetrahedronModel()
    vertices = tuple(tuple(float(v) for v in vertex) for vertex in model.vertices)
    return tuple((vertices[i], vertices[j]) for i, j in combinations(range(4), 2))
