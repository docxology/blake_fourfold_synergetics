"""Deterministic manuscript variables derived from project state."""

from __future__ import annotations

from pathlib import Path
import json
import re
from typing import Mapping

from .argument_graph import load_argument_graph
from .evidence import load_yaml
from .geometry import build_fourfold_atlas, verify_geometry_invariants
from .upstream_analysis import build_upstream_analysis
from .statistics import compute_visibility_statistics


TOKEN_RE = re.compile(r"\{\{([A-Z][A-Z0-9_]*)\}\}")


def generate_variables(project_root: str | Path) -> dict[str, str]:
    root = Path(project_root)
    atlas = build_fourfold_atlas()
    report = verify_geometry_invariants(atlas=atlas)
    citations = load_yaml(root / "data/citation_ledger.yaml").get("citations", [])
    graph = load_argument_graph(root / "data/argument_graph.yaml")
    visibility = compute_visibility_statistics(samples=720)
    analysis_path = root / "output/data/upstream_analysis.json"
    if analysis_path.exists():
        try:
            upstream = json.loads(analysis_path.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError):
            upstream = build_upstream_analysis(root)
    else:
        upstream = build_upstream_analysis(root)
    summary = upstream["summary"]
    return {
        "ATLAS_FRAMES": str(len(atlas.frames)),
        "ATLAS_OBSERVED_FACES": str(len(atlas.observed_faces)),
        "MAX_VISIBLE_FACES": str(max(len(frame.visible_faces) for frame in atlas.frames)),
        "GEOMETRY_INVARIANTS": "passed" if report.passed else "failed",
        "CITATION_COUNT": str(len(citations)),
        "GOLDEN_THREAD_NODES": str(len(graph.golden_thread)),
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
