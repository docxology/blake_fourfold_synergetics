"""Deterministic manuscript variables derived from project state."""

from __future__ import annotations

from pathlib import Path
import json
import logging
import re
from typing import Any, Mapping

from .argument_graph import ARGUMENT_GRAPH_OUTPUTS, load_argument_graph
from .evidence import load_yaml
from .geometry import BASIS, FACE_VERTICES, build_fourfold_atlas, canonical_visibility_cases, verify_geometry_invariants
from .models import EpistemicStatus
from .upstream_analysis import build_upstream_analysis
from .statistics import DEFAULT_VISIBILITY_SAMPLES, compute_visibility_statistics


logger = logging.getLogger(__name__)

TOKEN_RE = re.compile(r"\{\{([A-Z][A-Z0-9_]*)\}\}")

# The exact summary fields consumed below. A cached analysis artifact is only
# trusted when its schema version matches the builder and every one of these
# keys is present, so hydrated numbers can never silently diverge from — or
# KeyError against — a partially written or stale artifact.
UPSTREAM_SCHEMA_VERSION = 2
REQUIRED_SUMMARY_KEYS = frozenset(
    {
        "upstream_surfaces",
        "blake_targets",
        "blake_categories",
        "quadmath_api_surface",
        "synergetics_volume_ratio",
        "quadcraft_checks",
        "local_fonds",
        "fuller_sections",
        "upstream_pin_mismatches",
        "surface_checksums",
        "missing_surface_symbols",
        "private_metadata_matches",
        "private_metadata_status",
    }
)


def _load_cached_upstream(analysis_path: Path) -> dict[str, Any] | None:
    """Return a schema-valid cached analysis document, or None if unusable.

    A missing cache returns None quietly (the caller rebuilds). A cache that is
    present but corrupt or shape-invalid returns None *and logs a warning*, so a
    degraded artifact never silently masks a divergence between the tracked file
    and the hydrated manuscript.
    """

    if not analysis_path.exists():
        return None
    try:
        document = json.loads(analysis_path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as error:
        logger.warning(
            "Rebuilding upstream analysis: cached %s is unreadable (%s)", analysis_path, error
        )
        return None
    if not isinstance(document, dict) or document.get("schema_version") != UPSTREAM_SCHEMA_VERSION:
        logger.warning(
            "Rebuilding upstream analysis: cached %s has an unexpected schema", analysis_path
        )
        return None
    summary = document.get("summary")
    if not isinstance(summary, dict) or not REQUIRED_SUMMARY_KEYS <= set(summary):
        logger.warning(
            "Rebuilding upstream analysis: cached %s summary is incomplete", analysis_path
        )
        return None
    return document

SYNCHRONOUS_OBLIGATIONS = (
    "declared aspect set",
    "typed relations",
    "retained latent state",
    "regenerable sequential traversal",
    "source and rights boundaries",
    "reproducible reconstruction",
)

WARRANT_CLASS_DESCRIPTIONS = {
    "historical": "claims about Blake, Fuller, and their texts",
    "formal": "claims proved or checked by the geometry implementation",
    "interpretive": "analogies connecting the two domains",
    "software": "claims about reproducibility, provenance, and visualization",
    "rights-related": "claims about redistribution and metadata-only boundaries",
}


def _natural_list(values: tuple[str, ...], conjunction: str = "or") -> str:
    """Format a small generated set for readable manuscript prose."""

    if not values:
        return ""
    if len(values) == 1:
        return values[0]
    if len(values) == 2:
        return f"{values[0]} {conjunction} {values[1]}"
    return ", ".join(values[:-1]) + f", {conjunction} {values[-1]}"


def generate_variables(project_root: str | Path) -> dict[str, str]:
    root = Path(project_root)
    atlas = build_fourfold_atlas()
    report = verify_geometry_invariants(atlas=atlas)
    citations = load_yaml(root / "data/citation_ledger.yaml").get("citations", [])
    graph = load_argument_graph(root / "data/argument_graph.yaml")
    channels = load_yaml(root / "data/mappings/fourfold_channels.yaml").get("channels", [])
    synergetics_university = load_yaml(root / "data/synergetics_university_ledger.yaml").get("records", [])
    visibility = compute_visibility_statistics(samples=DEFAULT_VISIBILITY_SAMPLES)
    canonical_cases = canonical_visibility_cases()
    valid_cardinalities = tuple(str(frame.cardinality) for frame in canonical_cases.values())
    warrant_classes = tuple(status.value for status in EpistemicStatus)
    off_thread_nodes = tuple(node_id for node_id in graph.nodes if node_id not in graph.golden_thread)
    analysis_path = root / "output/data/upstream_analysis.json"
    upstream = _load_cached_upstream(analysis_path)
    if upstream is None:
        upstream = build_upstream_analysis(root)
    summary = upstream["summary"]
    return {
        "ATLAS_FRAMES": str(len(atlas.frames)),
        "ATLAS_OBSERVED_FACES": str(len(atlas.observed_faces)),
        "MAX_VISIBLE_FACES": str(max(len(frame.visible_faces) for frame in atlas.frames)),
        "FACE_COUNT": str(len(FACE_VERTICES)),
        "FACE_MAX_INDEX": str(len(FACE_VERTICES) - 1),
        "QUADRAY_BASIS_COUNT": str(len(BASIS)),
        "CHANNEL_COUNT": str(len(channels)),
        "VALID_FRAME_CARDINALITIES": _natural_list(valid_cardinalities, conjunction="or"),
        "VALID_FRAME_CARDINALITIES_AND": _natural_list(valid_cardinalities, conjunction="and"),
        "CANONICAL_CASE_COUNT": str(len(canonical_cases)),
        "GEOMETRY_INVARIANTS": "passed" if report.passed else "failed",
        "CITATION_COUNT": str(len(citations)),
        "SYNERGETICS_UNIVERSITY_ARTICLES": str(len(synergetics_university)),
        "WARRANT_CLASS_COUNT": str(len(warrant_classes)),
        "WARRANT_CLASS_LIST": _natural_list(warrant_classes, conjunction="and"),
        "WARRANT_CLASS_DETAILS": "\n".join(
            f"{index}. {WARRANT_CLASS_DESCRIPTIONS[status]}"
            for index, status in enumerate(warrant_classes, start=1)
        ),
        "SYNCHRONOUS_OBLIGATION_COUNT": str(len(SYNCHRONOUS_OBLIGATIONS)),
        "SYNCHRONOUS_OBLIGATION_DETAILS": "\n".join(
            f"{index}. {obligation}" for index, obligation in enumerate(SYNCHRONOUS_OBLIGATIONS, start=1)
        ),
        "GRAPH_NODE_COUNT": str(len(graph.nodes)),
        "GRAPH_EDGE_COUNT": str(len(graph.edges)),
        "GOLDEN_THREAD_NODES": str(len(graph.golden_thread)),
        "GOLDEN_THREAD_TRANSITIONS": str(max(0, len(graph.golden_thread) - 1)),
        "GOLDEN_THREAD_PATH": " → ".join(graph.golden_thread),
        "GRAPH_BRANCH_COUNT": str(len(off_thread_nodes)),
        "GRAPH_OUTPUT_COUNT": str(len(ARGUMENT_GRAPH_OUTPUTS)),
        "UPSTREAM_SURFACES": str(summary["upstream_surfaces"]),
        "BLAKE_TARGETS": str(summary["blake_targets"]),
        "BLAKE_CATEGORIES": str(summary["blake_categories"]),
        "QUADMATH_API_SURFACE": str(summary["quadmath_api_surface"]),
        "SYNERGETICS_VOLUME_RATIO": str(summary["synergetics_volume_ratio"]),
        "QUADCRAFT_CHECKS": str(summary["quadcraft_checks"]),
        "LOCAL_FONDS": str(summary["local_fonds"]),
        "FULLER_PRIVATE_SECTIONS": str(summary["fuller_sections"]),
        "UPSTREAM_PIN_MISMATCHES": str(summary["upstream_pin_mismatches"]),
        "SURFACE_CHECKSUMS": str(summary["surface_checksums"]),
        "MISSING_SURFACE_SYMBOLS": str(summary["missing_surface_symbols"]),
        "PRIVATE_METADATA_MATCHES": str(summary["private_metadata_matches"]),
        "PRIVATE_METADATA_STATUS": str(summary["private_metadata_status"]),
        "VISIBILITY_SAMPLES": str(visibility.samples),
        "VISIBILITY_NEGATIVE_CONTROL_BINS": " and ".join(str(value) for value in (0, len(FACE_VERTICES))),
        "MEAN_VISIBLE_FACES": f"{float(visibility.mean_visible_faces):.3f}",
        "MEAN_OBSERVABILITY": f"{float(visibility.mean_observability):.3f}",
        "VISIBLE_FACE_DISTRIBUTION": ", ".join(
            f"{face_count}:{count}" for face_count, count in visibility.distribution.items()
        ),
    }


def save_variables(variables: Mapping[str, str], output_path: str | Path) -> Path:
    """Persist the exact substitution map used for a manuscript build."""

    output = Path(output_path)
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(json.dumps(dict(sorted(variables.items())), indent=2) + "\n", encoding="utf-8")
    return output


def manuscript_tokens(project_root: str | Path) -> set[str]:
    """Return uppercase tokens in manuscript source, excluding guidance files."""

    root = Path(project_root) / "manuscript"
    excluded = {"AGENTS.md", "README.md", "SYNTAX.md"}
    text = "\n".join(path.read_text(encoding="utf-8") for path in root.glob("*.md") if path.name not in excluded)
    return set(TOKEN_RE.findall(text))


def unresolved_tokens(directory: str | Path) -> set[str]:
    """Find unresolved tokens in hydrated Markdown output."""

    directory = Path(directory)
    text = "\n".join(path.read_text(encoding="utf-8") for path in directory.glob("*.md"))
    return set(TOKEN_RE.findall(text))
