"""Typed domain models for the Fourfold Vision project."""

from __future__ import annotations

from dataclasses import dataclass
from enum import Enum
from fractions import Fraction
from typing import Mapping


class EpistemicStatus(str, Enum):
    """The kind of support attached to a project claim."""

    HISTORICAL = "historical"
    FORMAL = "formal"
    INTERPRETIVE = "interpretive"
    SOFTWARE = "software"


@dataclass(frozen=True)
class FourfoldState:
    """A four-channel state used to keep interpretation separate from geometry."""

    channels: Mapping[str, Fraction | float | int]
    semantic_map: Mapping[str, str]
    source_keys: tuple[str, ...]
    status: EpistemicStatus = EpistemicStatus.INTERPRETIVE

    def __post_init__(self) -> None:
        if len(self.channels) != 4:
            raise ValueError("FourfoldState requires exactly four channels")
        if set(self.channels) != set(self.semantic_map):
            raise ValueError("semantic_map must name exactly the four channels")
        if not self.source_keys:
            raise ValueError("a FourfoldState must retain source provenance")


@dataclass(frozen=True)
class ObservationFrame:
    """One partial camera observation of a tetrahedral model."""

    camera: tuple[float, float, float]
    projected_vertices: tuple[tuple[float, float], ...]
    visible_faces: tuple[int, ...]
    latent_faces: tuple[int, ...]
    projection_type: str = "orthographic"
    projection_parameters: tuple[tuple[str, float], ...] = ()

    def __post_init__(self) -> None:
        if len(self.projected_vertices) != 4:
            raise ValueError("an observation frame requires four projected vertices")
        visible = tuple(self.visible_faces)
        latent = tuple(self.latent_faces)
        if any(face not in range(4) for face in (*visible, *latent)):
            raise ValueError("face indices must be in the range 0..3")
        if tuple(sorted(set(visible))) != visible or tuple(sorted(set(latent))) != latent:
            raise ValueError("visible and latent faces must be sorted and duplicate-free")
        if set(visible) & set(latent):
            raise ValueError("visible and latent faces must be disjoint")
        if set(visible) | set(latent) != set(range(4)):
            raise ValueError("visible and latent faces must partition all four faces")
        if not self.projection_type:
            raise ValueError("projection_type must not be empty")
        parameter_names = tuple(name for name, _ in self.projection_parameters)
        if len(set(parameter_names)) != len(parameter_names):
            raise ValueError("projection parameters must have unique names")

    @property
    def observability(self) -> float:
        return len(self.visible_faces) / 4.0


@dataclass(frozen=True)
class FourfoldAtlas:
    """A set of partial frames and the union of their observed faces."""

    frames: tuple[ObservationFrame, ...]
    observed_faces: tuple[int, ...]

    def __post_init__(self) -> None:
        if any(face not in range(4) for face in self.observed_faces):
            raise ValueError("observed face indices must be in the range 0..3")
        if tuple(sorted(set(self.observed_faces))) != self.observed_faces:
            raise ValueError("observed_faces must be sorted and duplicate-free")
        expected = tuple(sorted({face for frame in self.frames for face in frame.visible_faces}))
        if expected != self.observed_faces:
            raise ValueError("observed_faces must equal the union of frame-visible faces")

    @property
    def complete(self) -> bool:
        return self.observed_faces == (0, 1, 2, 3)

    @property
    def reconstructed_atlas_state(self) -> tuple[int, ...]:
        """Return the indexed face state reconstructed across all frames."""

        return self.observed_faces

    @property
    def observability(self) -> float:
        """Return atlas-level face coverage, distinct from one-frame visibility."""

        return len(self.observed_faces) / 4.0


@dataclass(frozen=True)
class InvariantReport:
    passed: bool
    checks: Mapping[str, bool]
    errors: tuple[str, ...] = ()


@dataclass(frozen=True)
class ArgumentNode:
    node_id: str
    title: str
    kind: str
    source_keys: tuple[str, ...]
    status: EpistemicStatus


@dataclass(frozen=True)
class ArgumentEdge:
    source: str
    target: str
    relation: str


@dataclass(frozen=True)
class ArgumentGraph:
    nodes: Mapping[str, ArgumentNode]
    edges: tuple[ArgumentEdge, ...]
    golden_thread: tuple[str, ...]


@dataclass(frozen=True)
class EvidenceClaim:
    claim_id: str
    statement: str
    source_keys: tuple[str, ...]
    status: EpistemicStatus
    rights_status: str


@dataclass(frozen=True)
class UpstreamPin:
    name: str
    repository: str
    commit: str
    license: str
    source_scope: str
    selected_surface: str
    doi: str | None = None
