"""Deterministic camera-space statistics for the partial-observation model.

These statistics are diagnostics of the formal tetrahedron classifier. They do
not estimate human vision, Blake's perception, or the probability of a
particular viewpoint in the world. A Fibonacci sphere gives a reproducible,
approximately uniform sampling of camera directions without introducing a
random seed or a hidden simulation dependency.
"""

from __future__ import annotations

import json
from collections import Counter
from dataclasses import dataclass
from fractions import Fraction
import hashlib
from math import cos, isfinite, pi, sin, sqrt
from pathlib import Path
from typing import Any

from .geometry import TetrahedronModel, Vector3


# Publication figures and manuscript variables use one declared sampling
# contract.  Keeping the count here prevents prose, figures, and JSON from
# silently drifting to different diagnostics.
DEFAULT_VISIBILITY_SAMPLES = 720


@dataclass(frozen=True)
class VisibilityStatistics:
    """Summary of how many faces are classified visible across camera samples."""

    samples: int
    counts: tuple[tuple[int, int], ...]
    mean_visible_faces: Fraction
    method: str = "fibonacci_sphere_midpoints"
    allowed_cardinalities: tuple[int, ...] = (1, 2, 3)
    camera_domain: str = "strictly_exterior_remote_sphere"
    camera_center: tuple[float, float, float] = (0.0, 0.0, 0.0)
    camera_radius: float = 1000.0
    model_signature: str = ""
    generation_fingerprint: str = ""

    def __post_init__(self) -> None:
        if self.samples <= 0:
            raise ValueError("visibility statistics require at least one sample")
        keys = tuple(key for key, _ in self.counts)
        if keys != tuple(sorted(set(keys))) or any(key not in range(5) for key in keys):
            raise ValueError("visibility counts must use sorted unique keys from 0..4")
        if any(count < 0 for _, count in self.counts):
            raise ValueError("visibility counts must be non-negative")
        if sum(count for _, count in self.counts) != self.samples:
            raise ValueError("visibility counts must sum to the sample count")
        if not (Fraction(0) <= self.mean_visible_faces <= Fraction(4)):
            raise ValueError("mean visible faces must lie between zero and four")
        if not self.method.strip():
            raise ValueError("visibility statistics require a named method")
        if self.allowed_cardinalities != tuple(sorted(set(self.allowed_cardinalities))):
            raise ValueError("allowed cardinalities must be sorted and unique")
        if not self.allowed_cardinalities or any(value not in (1, 2, 3) for value in self.allowed_cardinalities):
            raise ValueError("allowed cardinalities must be a non-empty subset of 1, 2, and 3")
        if not self.camera_domain.strip():
            raise ValueError("visibility statistics require a named camera domain")
        if len(self.camera_center) != 3 or any(not isinstance(value, (int, float)) or not isfinite(float(value)) for value in self.camera_center):
            raise ValueError("camera center requires three numeric components")
        if not isinstance(self.camera_radius, (int, float)) or not isfinite(float(self.camera_radius)) or self.camera_radius <= 0:
            raise ValueError("camera radius must be positive")
        if self.model_signature and len(self.model_signature) != 64:
            raise ValueError("model signature must be a SHA-256 digest")
        if self.generation_fingerprint and len(self.generation_fingerprint) != 64:
            raise ValueError("generation fingerprint must be a SHA-256 digest")

    @property
    def distribution(self) -> dict[int, int]:
        """Return a complete face-count distribution, including zero bins."""

        observed = dict(self.counts)
        return {face_count: observed.get(face_count, 0) for face_count in range(5)}

    @property
    def mean_observability(self) -> Fraction:
        """Return the mean fraction of the four faces classified visible."""

        return self.mean_visible_faces / 4


def fibonacci_camera_directions(samples: int = DEFAULT_VISIBILITY_SAMPLES) -> tuple[Vector3, ...]:
    """Return deterministic, approximately uniform unit directions on a sphere."""

    if isinstance(samples, bool) or not isinstance(samples, int) or samples <= 0:
        raise ValueError("samples must be a positive integer")
    golden_angle = pi * (3.0 - sqrt(5.0))
    directions: list[Vector3] = []
    for index in range(samples):
        z = 1.0 - 2.0 * (index + 0.5) / samples
        radius = sqrt(max(0.0, 1.0 - z * z))
        angle = golden_angle * index
        directions.append((radius * cos(angle), radius * sin(angle), z))
    return tuple(directions)


def compute_visibility_statistics(
    model: TetrahedronModel | None = None, samples: int = DEFAULT_VISIBILITY_SAMPLES
) -> VisibilityStatistics:
    """Compute a reproducible distribution of visible-face counts."""

    model = model or TetrahedronModel()
    center = tuple(float(value) for value in model.centroid)
    # A model-aware remote sphere keeps translated and scaled tetrahedra in the
    # same declared exterior domain. The factor is deliberately large enough
    # that the diagnostic approximates the infinite-camera classifier.
    radius = max(model.extent * 1000.0, model.extent + 1.0)
    counter = Counter(
        len(model.visible_faces(tuple(center[index] + component * radius for index, component in enumerate(direction))))
        for direction in fibonacci_camera_directions(samples)
    )
    counts = tuple((face_count, counter.get(face_count, 0)) for face_count in range(5))
    total_visible = sum(face_count * count for face_count, count in counts)
    statistics = VisibilityStatistics(
        samples=samples,
        counts=counts,
        mean_visible_faces=Fraction(total_visible, samples),
        camera_center=center,
        camera_radius=radius,
        model_signature=model.signature,
    )
    return _with_fingerprint(statistics, model)


def _model_vertices_payload(model: TetrahedronModel) -> list[list[str]]:
    return [[str(value) for value in vertex] for vertex in model.vertices]


def _generation_payload(statistics: VisibilityStatistics, model: TetrahedronModel) -> dict[str, Any]:
    return {
        "method": statistics.method,
        "samples": statistics.samples,
        "camera_center": list(statistics.camera_center),
        "camera_radius": statistics.camera_radius,
        "model_vertices": _model_vertices_payload(model),
        "counts": {str(key): value for key, value in statistics.counts},
        "mean_visible_faces": str(statistics.mean_visible_faces),
    }


def _fingerprint(payload: dict[str, Any]) -> str:
    return hashlib.sha256(json.dumps(payload, sort_keys=True, separators=(",", ":")).encode("utf-8")).hexdigest()


def _with_fingerprint(statistics: VisibilityStatistics, model: TetrahedronModel) -> VisibilityStatistics:
    return VisibilityStatistics(
        **{
            **statistics.__dict__,
            "generation_fingerprint": _fingerprint(_generation_payload(statistics, model)),
        }
    )


def write_visibility_statistics(
    output_path: str | Path,
    samples: int = DEFAULT_VISIBILITY_SAMPLES,
    model: TetrahedronModel | None = None,
) -> Path:
    """Write the machine-readable diagnostic used by figures and manuscript QA."""

    model = model or TetrahedronModel()
    statistics = compute_visibility_statistics(model=model, samples=samples)
    document = {
        "schema_version": 2,
        "method": statistics.method,
        "samples": statistics.samples,
        "counts": {str(key): value for key, value in statistics.counts},
        "mean_visible_faces": str(statistics.mean_visible_faces),
        "mean_observability": str(statistics.mean_observability),
        "allowed_cardinalities": list(statistics.allowed_cardinalities),
        "camera_domain": statistics.camera_domain,
        "camera_center": list(statistics.camera_center),
        "camera_radius": statistics.camera_radius,
        "model_signature": statistics.model_signature,
        "model_vertices": _model_vertices_payload(model),
        "generation_fingerprint": statistics.generation_fingerprint,
        "interpretive_status": "formal_diagnostic_only",
    }
    output = Path(output_path)
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(json.dumps(document, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    return output


def validate_visibility_statistics(path: str | Path) -> tuple[str, ...]:
    """Validate and deterministically recompute a generated statistics artifact."""

    try:
        document = json.loads(Path(path).read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as error:
        return (f"visibility statistics unreadable: {error}",)
    if not isinstance(document, dict):
        return ("visibility statistics must be a JSON mapping",)
    errors: list[str] = []
    if document.get("schema_version") != 2:
        errors.append("visibility statistics must use schema_version 2")
    if not isinstance(document.get("counts"), dict):
        errors.append("visibility statistics counts must be a mapping")
        return tuple(errors)
    try:
        counts = tuple(sorted((int(key), int(value)) for key, value in document["counts"].items()))
        vertices = tuple(tuple(Fraction(value) for value in vertex) for vertex in document["model_vertices"])
        model = TetrahedronModel(vertices=vertices)
        statistics = VisibilityStatistics(
            samples=int(document["samples"]),
            counts=counts,
            mean_visible_faces=Fraction(document["mean_visible_faces"]),
            method=str(document["method"]),
            allowed_cardinalities=tuple(document.get("allowed_cardinalities", (1, 2, 3))),
            camera_domain=str(document.get("camera_domain", "strictly_exterior_remote_sphere")),
            camera_center=tuple(float(value) for value in document["camera_center"]),
            camera_radius=float(document["camera_radius"]),
            model_signature=str(document["model_signature"]),
            generation_fingerprint=str(document["generation_fingerprint"]),
        )
    except (KeyError, TypeError, ValueError, ZeroDivisionError) as error:
        errors.append(f"invalid visibility statistics: {error}")
        return tuple(errors)
    if str(statistics.mean_observability) != str(document.get("mean_observability")):
        errors.append("visibility mean observability is inconsistent")
    if document.get("interpretive_status") != "formal_diagnostic_only":
        errors.append("visibility statistics must be marked formal_diagnostic_only")
    if tuple(document.get("allowed_cardinalities", ())) != (1, 2, 3):
        errors.append("visibility statistics must declare allowed cardinalities 1, 2, and 3")
    if document.get("camera_domain") != "strictly_exterior_remote_sphere":
        errors.append("visibility statistics must declare a strictly exterior camera domain")
    if statistics.distribution[0] or statistics.distribution[4]:
        errors.append("strictly exterior visibility statistics must contain zero 0-face and 4-face samples")
    if statistics.model_signature != model.signature:
        errors.append("visibility statistics model signature does not match model vertices")
    expected = compute_visibility_statistics(model=model, samples=statistics.samples)
    for field in ("counts", "mean_visible_faces", "camera_center", "camera_radius", "model_signature", "generation_fingerprint"):
        if getattr(statistics, field) != getattr(expected, field):
            errors.append(f"visibility statistics forged or stale field: {field}")
    return tuple(errors)
