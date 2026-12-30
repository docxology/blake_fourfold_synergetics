"""Deterministic publication figures for the geometry and evidence atlas."""

from __future__ import annotations

import json
import hashlib
import shutil
from math import cos, pi, sin
from pathlib import Path
from typing import Iterable

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, Polygon
from mpl_toolkits.mplot3d.art3d import Poly3DCollection

from .argument_graph import load_argument_graph
from .evidence import fuller_aggregate_caption, fuller_manifest_is_synthetic, load_yaml, private_section_manifest_path
from .geometry import FACE_VERTICES, TetrahedronModel, build_fourfold_atlas, canonical_visibility_cases
from .statistics import DEFAULT_VISIBILITY_SAMPLES, compute_visibility_statistics

PALETTE = {
    "ink": "#1f2933",
    "blue": "#0072B2",
    "orange": "#E69F00",
    "green": "#009E73",
    "red": "#D55E00",
    "purple": "#CC79A7",
    "yellow": "#F0E442",
    "latent": "#D9E2EC",
}

FIGURE_SPECS = (
    ("fig:fourfold_tetrahedron", "fourfold_tetrahedron.png", "[FORMAL] Tetrahedral model with four indexed faces; color is a computational identifier, not a Blakean category."),
    ("fig:observation_atlas", "observation_atlas.png", "[FORMAL] Four partial orthographic camera frames whose union covers the four indexed faces without making any one frame complete."),
    ("fig:visibility_matrix", "visibility_matrix.png", "[FORMAL] Binary visibility matrix: each row is a partial camera frame; completeness appears only in the union across rows."),
    ("fig:visibility_statistics", "visibility_statistics.png", "[FORMAL] Exterior camera-space diagnostic: a finite Fibonacci-sphere sample classifies one, two, or three visible faces, never four; this is not a human-vision probability model."),
    ("fig:visibility_cardinality", "visibility_cardinality_sequence.png", "[FORMAL] Canonical exterior observations: face-on exposes one face, edge-oriented exposes two, and vertex-oriented exposes three; four-face visibility belongs only to the atlas."),
    ("fig:quadray_invariants", "quadray_invariants.png", "[FORMAL] Verification gate for the bridge: tetrahedral structure, exact volume, round-trip normalization, and partial-view cardinality."),
    ("fig:coordinate_conventions", "coordinate_conventions.png", "[FORMAL] Declared coordinate and volume conventions: the local rational model, Symergetics IVM units, and the QuadCraft browser reference are related but not silently equated."),
    ("fig:fourfold_channels", "fourfold_channels.png", "[INTERPRETIVE] Project-level channels—Vision, Imagination, Relation, and Totality—kept distinct from formal face indices."),
    ("fig:golden_thread", "golden_thread_graph.png", "[INTERPRETIVE] Selected golden-thread path through a larger source-backed graph of claims, tensions, formalizations, and release limits."),
    ("fig:golden_thread_tetrahedron", "golden_thread_tetrahedron.png", "[INTERPRETIVE] Blake’s golden-string image is used as a qualified traversal metaphor: a continuous thread winds around a tetrahedral model while a source-backed path remains distinct from the whole graph."),
    ("fig:blake_evidence_matrix", "blake_evidence_matrix.png", "[HISTORICAL] Substantive roles of the prior Blake portfolio, showing how comparison, perception, closure, value, and provenance enter the present argument."),
    ("fig:fuller_section_aggregate", "fuller_section_aggregate.png", fuller_aggregate_caption(False)),
    ("fig:synergetics_university_matrix", "synergetics_university_matrix.png", "[HISTORICAL] Article-role matrix for the Synergetics University reception cluster; these sources are citation-only related scholarship, not private Fuller text."),
)

FIGURE_METADATA = {
    "fig:fourfold_tetrahedron": {"epistemic_status": "formal", "claim_ids": ["perspective_partiality"], "source_scope": "generated_geometry", "rights_status": "public_safe"},
    "fig:observation_atlas": {"epistemic_status": "formal", "claim_ids": ["atlas_completeness", "visibility_cardinality"], "source_scope": "generated_geometry", "rights_status": "public_safe", "camera_domain": "strictly_exterior_atlas_fixtures", "cardinality": [1, 2, 3]},
    "fig:visibility_matrix": {"epistemic_status": "formal", "claim_ids": ["atlas_completeness", "visibility_cardinality"], "source_scope": "generated_geometry", "rights_status": "public_safe", "cardinality": [1, 2, 3], "atlas_coverage_cardinality": 4},
    "fig:visibility_statistics": {"epistemic_status": "formal", "claim_ids": ["camera_space_visibility_diagnostic", "visibility_cardinality"], "source_scope": "generated_geometry", "rights_status": "public_safe", "camera_domain": "strictly_exterior_remote_sphere", "cardinality": [1, 2, 3]},
    "fig:visibility_cardinality": {"epistemic_status": "formal", "claim_ids": ["visibility_cardinality"], "source_scope": "generated_geometry", "rights_status": "public_safe", "camera_domain": "strictly_exterior_canonical_cases", "cardinality": [1, 2, 3]},
    "fig:quadray_invariants": {"epistemic_status": "formal", "claim_ids": ["atlas_completeness", "upstream_reproducibility"], "source_scope": "generated_geometry", "rights_status": "public_safe"},
    "fig:coordinate_conventions": {"epistemic_status": "formal", "claim_ids": ["urner_quadray_provenance", "upstream_reproducibility"], "source_scope": "public_upstream_adapters", "rights_status": "public_safe"},
    "fig:fourfold_channels": {"epistemic_status": "interpretive", "claim_ids": ["qualified_structural_analogy"], "source_scope": "project_construct", "rights_status": "public_safe"},
    "fig:golden_thread": {"epistemic_status": "interpretive", "claim_ids": ["fuller_conjecture_multiple_routes", "synchronous_omnirational_form"], "source_scope": "source_backed_graph", "rights_status": "public_safe"},
    "fig:golden_thread_tetrahedron": {"epistemic_status": "interpretive", "claim_ids": ["golden_string_traversal", "fuller_conjecture_multiple_routes", "synchronous_omnirational_form"], "source_scope": "Blake_primary_plus_source_backed_graph_plus_generated_geometry", "rights_status": "public_safe", "camera_domain": "illustrative_model_not_observation", "cardinality": [1, 2, 3]},
    "fig:blake_evidence_matrix": {"epistemic_status": "historical", "claim_ids": ["qualified_structural_analogy", "corpus_rights_boundary"], "source_scope": "public_prior_work", "rights_status": "public_safe"},
    "fig:fuller_section_aggregate": {"epistemic_status": "rights-related", "claim_ids": ["corpus_rights_boundary"], "source_scope": "private_metadata_only", "rights_status": "metadata_only_private"},
    "fig:synergetics_university_matrix": {"epistemic_status": "historical", "claim_ids": ["media_figure_ground_bridge", "fuller_conjecture_multiple_routes"], "source_scope": "public_citation_only", "rights_status": "public_safe"},
}


def _save(fig: plt.Figure, output_dir: Path, name: str) -> Path:
    output_dir.mkdir(parents=True, exist_ok=True)
    path = output_dir / name
    fig.savefig(path, dpi=300, bbox_inches="tight", facecolor="white")
    plt.close(fig)
    return path


def install_cover_asset(output_dir: str | Path, source_path: str | Path) -> Path:
    """Copy the versioned editorial cover into the generated figure surface."""

    output_dir = Path(output_dir)
    source = Path(source_path)
    if not source.is_file():
        raise FileNotFoundError(f"cover asset not found: {source}")
    output_dir.mkdir(parents=True, exist_ok=True)
    destination = output_dir / "fourfold_vision_cover.png"
    shutil.copy2(source, destination)
    return destination


def write_figure_registry(output_dir: str | Path, manifest_path: Path) -> Path:
    """Write the template validator's fail-closed figure registry."""

    output_dir = Path(output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)
    registry = {
        label: {
            "figure_id": f"figure_{index:03d}",
            "filename": filename,
            "caption": caption,
            "label": label,
            "section": "Visual Atlas",
            "width": "0.88\\textwidth",
            "placement": "h",
            "generated_by": "scripts/build_figures.py",
            "metadata": {
                "palette": "Wong-2011",
                "accessibility_note": caption,
                "alt_text": caption,
                **FIGURE_METADATA.get(label, {}),
            },
        }
        for index, (label, filename, caption) in enumerate(FIGURE_SPECS)
    }
    aggregate = registry["fig:fuller_section_aggregate"]
    synthetic = fuller_manifest_is_synthetic(manifest_path, load_yaml(manifest_path))
    caption = fuller_aggregate_caption(synthetic)
    aggregate["caption"] = caption
    aggregate["metadata"].update(
        synthetic=synthetic,
        source_scope="synthetic_fixture" if synthetic else "private_metadata_only",
        rights_status="synthetic_preview_only" if synthetic else "metadata_only_private",
        manifest_sha256=_file_sha256(manifest_path),
        accessibility_note=caption,
        alt_text=caption,
    )
    for record in registry.values():
        artifact = output_dir / record["filename"]
        if artifact.is_file():
            width, height = _png_dimensions(artifact)
            if record is aggregate and synthetic:
                # PDF writers change PNG encoding. Bind the decoded plot as well.
                record["metadata"]["artifact_rgb_sha256"] = _rgb_sha256(artifact)
            record["metadata"].update(
                {
                    "artifact_sha256": _file_sha256(artifact),
                    "artifact_bytes": artifact.stat().st_size,
                    "pixel_dimensions": [width, height],
                }
            )
    path = output_dir / "figure_registry.json"
    path.write_text(json.dumps(registry, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    return path


def _file_sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def _rgb_sha256(path: Path) -> str:
    """Bind shape and RGB samples independently of PNG compression and metadata."""
    image = plt.imread(path, format="png")
    if image.ndim != 3 or image.shape[2] not in (3, 4):
        raise ValueError("expected an RGB plot")
    pixels = (image[:, :, :3] * 255).round().astype("uint8")
    digest = hashlib.sha256(str(pixels.shape).encode("ascii"))
    digest.update(pixels.tobytes())
    return digest.hexdigest()


def _png_dimensions(path: Path) -> tuple[int, int]:
    payload = path.read_bytes()
    if payload[:8] != b"\x89PNG\r\n\x1a\n" or payload[12:16] != b"IHDR" or len(payload) < 24:
        raise ValueError("PNG signature or IHDR is invalid")
    width = int.from_bytes(payload[16:20], "big")
    height = int.from_bytes(payload[20:24], "big")
    if width <= 0 or height <= 0:
        raise ValueError("PNG dimensions must be positive")
    return width, height


def validate_figure_registry(
    registry_path: str | Path,
    output_dir: str | Path,
    manuscript_dir: str | Path | None = None,
    *,
    project_root: str | Path | None = None,
    claim_ids: Iterable[str] | None = None,
) -> tuple[str, ...]:
    """Fail closed when a registry points at missing or altered figures."""

    registry_path = Path(registry_path)
    output_dir = Path(output_dir)
    errors: list[str] = []
    try:
        registry = json.loads(registry_path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as error:
        return (f"figure registry unreadable: {error}",)
    if not isinstance(registry, dict):
        return ("figure registry must be a mapping",)
    expected = {label: (filename, caption) for label, filename, caption in FIGURE_SPECS}
    if set(registry) != set(expected):
        missing = sorted(set(expected) - set(registry))
        extra = sorted(set(registry) - set(expected))
        if missing:
            errors.append("figure registry missing: " + ", ".join(missing))
        if extra:
            errors.append("figure registry has unexpected entries: " + ", ".join(extra))
    for label, (filename, caption) in expected.items():
        record = registry.get(label)
        if not isinstance(record, dict):
            errors.append(f"figure registry record is not a mapping: {label}")
            continue
        if record.get("filename") != filename:
            errors.append(f"figure registry filename mismatch: {label}")
        metadata = record.get("metadata", {})
        if label == "fig:fuller_section_aggregate":
            synthetic = metadata.get("synthetic")
            if type(synthetic) is not bool:
                errors.append(f"aggregate fixture flag missing: {label}")
            else:
                caption = fuller_aggregate_caption(synthetic)
                expected_scope = "synthetic_fixture" if synthetic else "private_metadata_only"
                if metadata.get("source_scope") != expected_scope or metadata.get("alt_text") != caption:
                    errors.append(f"aggregate input scope mismatch: {label}")
            if manuscript_dir is not None:
                source_root = Path(project_root) if project_root is not None else Path(manuscript_dir).parent
                manifest_path = private_section_manifest_path(source_root)
                if (
                    not manifest_path.is_file()
                    or metadata.get("manifest_sha256") != _file_sha256(manifest_path)
                    or synthetic is not fuller_manifest_is_synthetic(manifest_path, load_yaml(manifest_path))
                ):
                    errors.append(f"aggregate input manifest mismatch: {label}")
        if record.get("caption") != caption:
            errors.append(f"figure registry caption mismatch: {label}")
        if record.get("label") != label:
            errors.append(f"figure registry label mismatch: {label}")
        if metadata.get("epistemic_status") not in {"historical", "formal", "interpretive", "software", "rights-related"}:
            errors.append(f"figure has no epistemic status: {label}")
        if not metadata.get("claim_ids"):
            errors.append(f"figure has no claim ids: {label}")
        elif claim_ids is not None:
            known_claim_ids = set(claim_ids)
            figure_claim_ids = metadata.get("claim_ids")
            if not isinstance(figure_claim_ids, list):
                errors.append(f"figure claim ids are not a list: {label}")
            else:
                for claim_id in figure_claim_ids:
                    if claim_id not in known_claim_ids:
                        errors.append(f"figure claim id not in claim ledger: {label} -> {claim_id}")
        if not metadata.get("source_scope"):
            errors.append(f"figure has no source scope: {label}")
        if not metadata.get("rights_status"):
            errors.append(f"figure has no rights status: {label}")
        alt_text = metadata.get("alt_text")
        if not isinstance(alt_text, str) or not alt_text.strip():
            errors.append(f"figure has no alt text: {label}")
        accessibility_note = metadata.get("accessibility_note")
        if not isinstance(accessibility_note, str) or not accessibility_note.strip():
            errors.append(f"figure has no accessibility note: {label}")
        figure_path = output_dir / filename
        if not figure_path.is_file():
            # The synthetic section-aggregate PNG is generated for the preview
            # but excluded from the public release allowlist and gitignored, so
            # a clean public checkout legitimately lacks it.
            if label == "fig:fuller_section_aggregate" and metadata.get("synthetic") is True:
                continue
            errors.append(f"figure artifact missing or too small: {filename}")
            continue
        try:
            dimensions = _png_dimensions(figure_path)
        except (OSError, ValueError) as error:
            errors.append(f"figure artifact is not a valid PNG: {filename} ({error})")
            continue
        if figure_path.stat().st_size <= 1000:
            errors.append(f"figure artifact missing or too small: {filename}")
        if metadata.get("artifact_sha256") != _file_sha256(figure_path):
            errors.append(f"figure checksum mismatch: {filename}")
        if metadata.get("artifact_bytes") != figure_path.stat().st_size:
            errors.append(f"figure byte count mismatch: {filename}")
        if metadata.get("pixel_dimensions") != list(dimensions):
            errors.append(f"figure dimensions mismatch: {filename}")
    if manuscript_dir is not None:
        manuscript = "\n".join(
            path.read_text(encoding="utf-8")
            for path in Path(manuscript_dir).glob("*.md")
            if path.name not in {"AGENTS.md", "README.md", "SYNTAX.md"}
        )
        for label, (filename, _) in expected.items():
            if filename not in manuscript:
                errors.append(f"figure is not referenced by manuscript: {label}")
    return tuple(errors)


def generate_tetrahedron_figure(output_dir: Path) -> Path:
    model = TetrahedronModel()
    vertices = [tuple(float(value) for value in vertex) for vertex in model.vertices]
    fig = plt.figure(figsize=(7, 6))
    axis = fig.add_subplot(111, projection="3d")
    face_colors = [PALETTE["blue"], PALETTE["orange"], PALETTE["green"], PALETTE["purple"]]
    faces = [[vertices[index] for index in face] for face in FACE_VERTICES]
    axis.add_collection3d(Poly3DCollection(faces, alpha=0.42, facecolors=face_colors, edgecolors=PALETTE["ink"]))
    for index, vertex in enumerate(vertices):
        axis.scatter(*vertex, color=PALETTE["ink"], s=36)
        axis.text(vertex[0], vertex[1], vertex[2], f"  q{index + 1}", color=PALETTE["ink"])
    axis.set_title("Formal tetrahedral basis\n(one frame remains partial)")
    axis.set_xlabel("x")
    axis.set_ylabel("y")
    axis.set_zlabel("z")
    axis.view_init(elev=20, azim=35)
    return _save(fig, output_dir, "fourfold_tetrahedron.png")


def generate_observation_atlas_figure(output_dir: Path) -> Path:
    atlas = build_fourfold_atlas()
    fig, axes = plt.subplots(2, 2, figsize=(8, 7))
    colors = [PALETTE["blue"], PALETTE["orange"], PALETTE["green"], PALETTE["purple"]]
    for axis, frame_index in zip(axes.flat, range(len(atlas.frames))):
        frame = atlas.frames[frame_index]
        for face_index, face in enumerate(FACE_VERTICES):
            points = [frame.projected_vertices[index] for index in (*face, face[0])]
            color = colors[face_index] if face_index in frame.visible_faces else PALETTE["latent"]
            axis.add_patch(Polygon(points, closed=True, facecolor=color, edgecolor=PALETTE["ink"], alpha=0.65))
        for index, point in enumerate(frame.projected_vertices):
            axis.scatter(*point, color=PALETTE["ink"], s=20)
            axis.text(point[0], point[1], f" {index + 1}", fontsize=8)
        axis.set_aspect("equal")
        axis.set_title(f"Frame {frame_index + 1}: visible {tuple(face + 1 for face in frame.visible_faces)}")
        axis.set_xticks([])
        axis.set_yticks([])
    fig.suptitle("Partial orthographic projections and the complete four-face atlas", fontsize=14)
    fig.text(0.5, 0.025, "Pale faces are latent in the selected frame; the atlas-level union covers all four.", ha="center", fontsize=9, color=PALETTE["ink"])
    fig.tight_layout(rect=(0, 0.065, 1, 0.93))
    return _save(fig, output_dir, "observation_atlas.png")


def generate_invariants_figure(output_dir: Path) -> Path:
    model = TetrahedronModel()
    atlas = build_fourfold_atlas(model)
    fig, axis = plt.subplots(figsize=(8, 4.5))
    labels = ["vertices", "faces", "volume > 0", "max faces\nper view", "atlas faces"]
    values = [4, 4, 1, max(len(frame.visible_faces) for frame in atlas.frames), len(atlas.observed_faces)]
    bars = axis.bar(labels, values, color=[PALETTE["blue"], PALETTE["orange"], PALETTE["green"], PALETTE["red"], PALETTE["purple"]])
    axis.set_ylim(0, 5)
    axis.set_ylabel("invariant value")
    axis.set_title(f"Geometry invariants; exact tetrahedron volume = {model.volume()}")
    for bar, value in zip(bars, values):
        axis.text(bar.get_x() + bar.get_width() / 2, value + 0.08, str(value), ha="center")
    fig.tight_layout()
    return _save(fig, output_dir, "quadray_invariants.png")


def generate_coordinate_conventions_figure(output_dir: Path) -> Path:
    """Make unit and scale distinctions visible before ratios are compared."""

    fig, axis = plt.subplots(figsize=(9.5, 4.6))
    axis.axis("off")
    axis.set_title("Coordinate conventions: related structures, declared units", fontsize=14, pad=18)
    columns = ["surface", "basis / normalization", "volume convention", "role in this paper"]
    rows = [
        ["local exact\nmodel", "four sign vectors\n(unit scale)", "$V=8/3$\n(Cartesian)", "round-trip +\nvisibility"],
        ["Symergetics", "IVM normalized\ncoordinates", "tetra = 1;\nratio 1:4:20", "polyhedral\nprecedent"],
        ["QuadCraft", "browser Quadray\nscale constants", "identity-suite\nconventions", "projection\nreference"],
    ]
    table = axis.table(cellText=rows, colLabels=columns, loc="center", cellLoc="left", colLoc="left", colWidths=[0.18, 0.28, 0.25, 0.27])
    table.auto_set_font_size(False)
    table.set_fontsize(8.5)
    table.scale(1, 2.45)
    for (row, column), cell in table.get_celld().items():
        cell.set_edgecolor(PALETTE["latent"])
        if row == 0:
            cell.set_facecolor(PALETTE["ink"])
            cell.get_text().set_color("white")
            cell.get_text().set_weight("bold")
        elif column == 0:
            color = [PALETTE["blue"], PALETTE["orange"], PALETTE["green"]][row - 1]
            cell.set_facecolor(color)
            cell.get_text().set_color("white")
            cell.get_text().set_weight("bold")
        else:
            cell.set_facecolor("#F7F9FB")
    axis.text(0.5, 0.06, r"Scale law: visibility is unchanged by $s$; volume transforms as $V(sM)=s^3V(M)$. Ratios travel across conventions only when the normalization is declared.", ha="center", va="center", fontsize=9, color=PALETTE["ink"])
    return _save(fig, output_dir, "coordinate_conventions.png")


def generate_visibility_matrix_figure(output_dir: Path) -> Path:
    atlas = build_fourfold_atlas()
    values = [
        [1 if face in frame.visible_faces else 0 for face in range(4)]
        for frame in atlas.frames
    ]
    fig, axis = plt.subplots(figsize=(7.2, 3.8))
    image = axis.imshow(values, cmap="Blues", vmin=0, vmax=1, aspect="auto")
    axis.set_xticks(range(4), ["face 1", "face 2", "face 3", "face 4"])
    axis.set_yticks(range(len(values)), [f"frame {index + 1}" for index in range(len(values))])
    axis.set_title("Visibility matrix: every frame is partial; the atlas is complete")
    axis.set_xlabel("indexed face; column-wise union = atlas coverage")
    for row_index, row in enumerate(values):
        for column_index, value in enumerate(row):
            axis.text(column_index, row_index, "visible" if value else "latent", ha="center", va="center", fontsize=8, color="white" if value else PALETTE["ink"])
    fig.colorbar(image, ax=axis, ticks=[0, 1], label="state")
    fig.tight_layout()
    return _save(fig, output_dir, "visibility_matrix.png")


def generate_visibility_statistics_figure(output_dir: Path) -> Path:
    """Plot a finite, deterministic camera-direction diagnostic."""

    statistics = compute_visibility_statistics(samples=DEFAULT_VISIBILITY_SAMPLES)
    distribution = statistics.distribution
    labels = ["0", "1", "2", "3", "4"]
    colors = [PALETTE["latent"], PALETTE["blue"], PALETTE["orange"], PALETTE["green"], PALETTE["red"]]
    fig, axis = plt.subplots(figsize=(7.4, 4.2))
    bars = axis.bar(labels, [distribution[index] for index in range(5)], color=colors, edgecolor=PALETTE["ink"])
    axis.set_xlabel("number of indexed faces classified visible")
    axis.set_ylabel(f"camera directions (n={statistics.samples})")
    axis.set_title("Camera-space diagnostic: no sampled frame exposes four faces")
    axis.set_ylim(0, max(distribution.values()) * 1.2)
    for bar, face_count in zip(bars, range(5)):
        count = distribution[face_count]
        fraction = count / statistics.samples
        axis.text(bar.get_x() + bar.get_width() / 2, count + statistics.samples * 0.02, f"{count}\n({fraction:.1%})", ha="center", va="bottom", fontsize=8)
    axis.text(0.5, -0.23, "Fibonacci-sphere midpoints; formal classifier only, not a human-vision probability model.", transform=axis.transAxes, ha="center", fontsize=8.5, color=PALETTE["ink"])
    fig.tight_layout()
    return _save(fig, output_dir, "visibility_statistics.png")


def generate_visibility_cardinality_figure(output_dir: Path) -> Path:
    """Show the exact face-on, edge-oriented, and vertex-oriented cases."""

    cases = canonical_visibility_cases()
    colors = [PALETTE["blue"], PALETTE["orange"], PALETTE["green"], PALETTE["purple"]]
    fig, axes = plt.subplots(1, 3, figsize=(10.2, 3.7))
    for axis, (label, frame) in zip(axes, cases.items()):
        for face_index, face in enumerate(FACE_VERTICES):
            points = [frame.projected_vertices[index] for index in (*face, face[0])]
            color = colors[face_index] if face_index in frame.visible_faces else PALETTE["latent"]
            axis.add_patch(Polygon(points, closed=True, facecolor=color, edgecolor=PALETTE["ink"], alpha=0.72))
        axis.set_aspect("equal")
        axis.set_title(label, fontsize=10)
        axis.text(0.5, -0.10, f"visible = {frame.cardinality}; latent = {4 - frame.cardinality}", transform=axis.transAxes, ha="center", fontsize=8.5)
        axis.set_xticks([])
        axis.set_yticks([])
    fig.suptitle("Exterior visibility cardinality: one, two, or three; never four", fontsize=13)
    fig.text(0.5, 0.02, "Straight-on to a face is the one-face case. Four faces are retained only by the reconstructed atlas.", ha="center", fontsize=8.8, color=PALETTE["ink"])
    fig.tight_layout(rect=(0, 0.08, 1, 0.90))
    return _save(fig, output_dir, "visibility_cardinality_sequence.png")


def generate_channel_mapping_figure(output_dir: Path, mapping_path: Path | None = None) -> Path:
    if mapping_path is None:
        mapping_path = output_dir.parents[1] / "data/mappings/fourfold_channels.yaml"
    mapping = load_yaml(mapping_path)
    channels = mapping.get("channels", [])
    fig, axis = plt.subplots(figsize=(10, 5.2))
    axis.set_xlim(0, 1)
    axis.set_ylim(0, 1)
    axis.axis("off")
    axis.set_title("Fourfold channels: interpretive mapping kept distinct from formal indices", fontsize=14, pad=18)
    colors = [PALETTE["blue"], PALETTE["orange"], PALETTE["green"], PALETTE["purple"]]
    for index, channel in enumerate(channels):
        y = 0.78 - index * 0.18
        axis.add_patch(FancyBboxPatch((0.04, y - 0.065), 0.92, 0.13, boxstyle="round,pad=0.012", facecolor=colors[index % len(colors)], alpha=0.15, edgecolor=colors[index % len(colors)], linewidth=1.6))
        axis.text(0.07, y + 0.018, f"{channel.get('label', channel.get('id', 'channel'))}  ·  {channel.get('id', '')}", fontsize=10, weight="bold", color=PALETTE["ink"])
        axis.text(0.07, y - 0.025, str(channel.get("gloss", "")), fontsize=8.5, color=PALETTE["ink"])
        axis.text(0.93, y, "project construct", ha="right", va="center", fontsize=8, color=PALETTE["red"])
    axis.text(0.04, 0.035, "Source keys and epistemic status remain in data/mappings/fourfold_channels.yaml; no historical identity is asserted.", fontsize=8.5, color=PALETTE["ink"])
    return _save(fig, output_dir, "fourfold_channels.png")


def generate_argument_graph_figure(output_dir: Path, graph_path: Path) -> Path:
    graph = load_argument_graph(graph_path)
    fig, axis = plt.subplots(figsize=(12, 5.2))
    display_labels = {node_id: node_id.replace("_", " ") for node_id in graph.nodes}
    display_labels.update(
        {
            "tetrahedron": "tetra",
            "golden_string": "golden\nstring",
            "historical_gap": "historical\ngap",
            "value_fracture": "value\nfracture",
            "private_boundary": "private\nboundary",
            "camera_statistic": "camera\nstatistic",
        }
    )
    positions = {node_id: (index, 0.0) for index, node_id in enumerate(graph.golden_thread)}
    branches = [node_id for node_id in graph.nodes if node_id not in positions]
    branch_span = max(0.0, len(graph.golden_thread) - 1.6)
    for index, node_id in enumerate(branches):
        fraction = index / max(1, len(branches) - 1)
        positions[node_id] = (0.8 + fraction * branch_span, -1.35)
    for edge in graph.edges:
        if edge.source not in positions or edge.target not in positions:
            continue
        color = "#C69214" if edge.source in graph.golden_thread and edge.target in graph.golden_thread else PALETTE["latent"]
        axis.annotate("", xy=positions[edge.target], xytext=positions[edge.source], arrowprops={"arrowstyle": "->", "lw": 1.6, "color": color, "alpha": 0.9})
    for node_id, node in graph.nodes.items():
        x, y = positions[node_id]
        axis.scatter([x], [y], s=900, color=PALETTE["blue"] if node_id in graph.golden_thread else PALETTE["latent"], edgecolor=PALETTE["ink"], zorder=3)
        axis.text(x, y, display_labels[node_id], ha="center", va="center", fontsize=7.5, color="white" if node_id in graph.golden_thread else PALETTE["ink"])
    axis.set_xlim(-0.9, max(len(graph.golden_thread), len(branches)) - 0.3)
    axis.set_ylim(-1.85, 0.6)
    axis.axis("off")
    axis.set_title("Golden thread: a readable path through a radiating argument graph")
    axis.text(0.5, -0.14, "Blue nodes and gold edges = selected golden thread; pale nodes and edges = retained branches, tensions, and release limits.", transform=axis.transAxes, ha="center", va="top", fontsize=9, color=PALETTE["ink"])
    return _save(fig, output_dir, "golden_thread_graph.png")


def generate_golden_thread_tetrahedron_figure(output_dir: Path, graph_path: Path) -> Path:
    """Pair Blake's golden-string metaphor with the executable graph boundary.

    The left panel is intentionally illustrative rather than a camera frame:
    a gold line winds around the tetrahedral object.  The right panel makes the
    scholarly qualification visible by showing the selected path inside the
    larger source-backed graph.  The figure therefore connects metaphor,
    formal object, and traversal without presenting the metaphor as historical
    evidence or the path as an exhaustive system.
    """

    model = TetrahedronModel()
    vertices = [tuple(float(value) for value in vertex) for vertex in model.vertices]
    center = tuple(float(value) for value in model.centroid)
    faces = [[vertices[index] for index in face] for face in FACE_VERTICES]
    face_colors = [PALETTE["blue"], PALETTE["orange"], PALETTE["green"], PALETTE["purple"]]

    fig = plt.figure(figsize=(12.4, 5.9))
    axis_3d = fig.add_subplot(1, 2, 1, projection="3d")
    axis_graph = fig.add_subplot(1, 2, 2)

    axis_3d.add_collection3d(
        Poly3DCollection(
            faces,
            alpha=0.24,
            facecolors=face_colors,
            edgecolors=PALETTE["ink"],
            linewidths=1.0,
        )
    )
    for start, end in ((vertices[i], vertices[j]) for i in range(4) for j in range(i + 1, 4)):
        axis_3d.plot(
            [start[0], end[0]],
            [start[1], end[1]],
            [start[2], end[2]],
            color=PALETTE["ink"],
            linewidth=0.8,
            alpha=0.55,
        )

    thread_x: list[float] = []
    thread_y: list[float] = []
    thread_z: list[float] = []
    turns = 3.0
    for index in range(361):
        theta = turns * 2.0 * pi * index / 360.0
        radius = 1.46 + 0.16 * sin(3.0 * theta)
        thread_x.append(center[0] + radius * cos(theta))
        thread_y.append(center[1] + 0.92 * radius * sin(theta))
        thread_z.append(center[2] + 0.62 * radius * sin(2.0 * theta))
    axis_3d.plot(thread_x, thread_y, thread_z, color="#6B4E00", linewidth=4.0, alpha=0.35)
    axis_3d.plot(thread_x, thread_y, thread_z, color="#C69214", linewidth=2.1, alpha=0.98)
    axis_3d.scatter([center[0]], [center[1]], [center[2]], s=36, color="#C69214", edgecolor="white", linewidth=0.8, zorder=5)
    axis_3d.set_title("A golden string around a bounded whole", fontsize=13, pad=14)
    axis_3d.set_xlabel("x")
    axis_3d.set_ylabel("y")
    axis_3d.set_zlabel("z")
    axis_3d.view_init(elev=22, azim=34)
    axis_3d.set_box_aspect((1.0, 1.0, 1.0))
    axis_3d.text2D(0.02, 0.96, "[INTERPRETIVE] illustrative thread; not a literal viewpoint", transform=axis_3d.transAxes, fontsize=8.0, color=PALETTE["red"], va="top")

    graph = load_argument_graph(graph_path)
    positions = {node_id: (index, 0.0) for index, node_id in enumerate(graph.golden_thread)}
    branches = [node_id for node_id in graph.nodes if node_id not in positions]
    branch_span = max(0.0, len(graph.golden_thread) - 1.6)
    for index, node_id in enumerate(branches):
        fraction = index / max(1, len(branches) - 1)
        positions[node_id] = (0.8 + fraction * branch_span, -1.15)
    for edge in graph.edges:
        if edge.source not in positions or edge.target not in positions:
            continue
        selected = edge.source in graph.golden_thread and edge.target in graph.golden_thread
        axis_graph.annotate(
            "",
            xy=positions[edge.target],
            xytext=positions[edge.source],
            arrowprops={
                "arrowstyle": "->",
                "lw": 2.8 if selected else 1.0,
                "color": "#C69214" if selected else PALETTE["latent"],
                "alpha": 0.95 if selected else 0.8,
                "connectionstyle": "arc3,rad=0.04" if selected else "arc3,rad=-0.08",
            },
        )
    display_labels = {node_id: node_id.replace("_", " ") for node_id in graph.nodes}
    display_labels.update({"golden_string": "golden\nstring", "tetrahedron": "tetra", "camera_statistic": "camera\nstatistic"})
    for node_id, (x, y) in positions.items():
        selected = node_id in graph.golden_thread
        axis_graph.scatter([x], [y], s=780 if selected else 480, color="#C69214" if selected else PALETTE["latent"], edgecolor=PALETTE["ink"], zorder=3)
        axis_graph.text(x, y, display_labels[node_id], ha="center", va="center", fontsize=7.4, color="white" if selected else PALETTE["ink"])
    axis_graph.set_xlim(-0.9, max(len(graph.golden_thread), len(branches)) - 0.3)
    axis_graph.set_ylim(-1.65, 0.55)
    axis_graph.axis("off")
    axis_graph.set_title("The path is a thread through, not the whole of, the graph", fontsize=13, pad=14)
    axis_graph.text(0.5, -0.08, "Blake supplies the image of wayfaring; the graph supplies typed sources, relations, branches, and limits.", transform=axis_graph.transAxes, ha="center", va="top", fontsize=8.5, color=PALETTE["ink"])
    fig.suptitle("Golden string / golden thread: continuity without closure", fontsize=15, y=0.995)
    fig.tight_layout(rect=(0, 0.02, 1, 0.95))
    return _save(fig, output_dir, "golden_thread_tetrahedron.png")


def generate_evidence_matrix_figure(output_dir: Path) -> Path:
    works = ["Blake–Fuller", "MathArt", "Agent/Niche", "Doors", "Pragmatism", "Jiang", "Bimetalism", "Mapping"]
    themes = ["fourfold", "single\nvision", "Fuller", "geometry", "evidence"]
    values = [
        [1, 0, 1, 1, 1],
        [1, 1, 0, 1, 0],
        [1, 0, 1, 1, 1],
        [1, 1, 0, 0, 1],
        [1, 0, 1, 1, 1],
        [0, 1, 0, 0, 1],
        [0, 1, 0, 0, 1],
        [0, 0, 0, 0, 1],
    ]
    fig, axis = plt.subplots(figsize=(7.5, 5))
    image = axis.imshow(values, cmap="Blues", vmin=0, vmax=1, aspect="auto")
    axis.set_xticks(range(len(themes)), themes)
    axis.set_yticks(range(len(works)), works)
    axis.set_title("Prior Blake work as a source-backed evidence matrix")
    for row_index, row in enumerate(values):
        for column_index, value in enumerate(row):
            axis.text(column_index, row_index, "●" if value else "", ha="center", va="center", color=PALETTE["ink"])
    fig.colorbar(image, ax=axis, ticks=[0, 1], label="substantive role")
    fig.tight_layout()
    return _save(fig, output_dir, "blake_evidence_matrix.png")


def generate_private_aggregate_figure(output_dir: Path, manifest_path: Path | None = None) -> Path:
    if manifest_path is None:
        manifest_path = private_section_manifest_path(output_dir.parents[1])
    manifest = load_yaml(manifest_path)
    sections = manifest.get("sections", [])
    synthetic = fuller_manifest_is_synthetic(manifest_path, manifest)
    section_ids = [str(section["id"]).removeprefix("section_") for section in sections]
    values = [float(section.get("size_bytes", 0)) / 1000.0 for section in sections]
    positions = range(1, len(values) + 1)
    fig, axis = plt.subplots(figsize=(8, 4))
    axis.plot(positions, values, marker="o", color=PALETTE["green"], linewidth=2)
    axis.fill_between(positions, values, color=PALETTE["green"], alpha=0.15)
    if synthetic:
        axis.set_xticks(positions)
        axis.set_xlabel("fixture record number")
    else:
        axis.set_xticks(positions, section_ids, rotation=45, ha="right", fontsize=8)
        axis.set_xlabel("section identifier")
    axis.set_title("Synthetic fixture: invented section sizes" if synthetic else "Fuller metadata-only section sizes")
    axis.set_ylabel("manifested blob size (kB)")
    axis.grid(axis="y", alpha=0.25)
    fig.tight_layout()
    return _save(fig, output_dir, "fuller_section_aggregate.png")


def generate_synergetics_university_matrix_figure(output_dir: Path, ledger_path: Path) -> Path:
    """Render the article-level related-scholarship ledger as a matrix."""

    ledger = load_yaml(ledger_path)
    records = ledger.get("records", [])
    labels = [str(record.get("short_label", record.get("citation_key", "source"))) for record in records]
    roles = [str(record.get("role", "related scholarship")) for record in records]
    sections = [len(record.get("manuscript_sections", [])) for record in records]
    claims = [len(record.get("claim_ids", [])) for record in records]
    fig, axis = plt.subplots(figsize=(9.2, max(4.4, len(records) * 0.48)))
    axis.axis("off")
    axis.set_title("Synergetics University reception cluster: source roles and manuscript reach", fontsize=13, pad=16)
    table_data = [[labels[index], roles[index], sections[index], claims[index]] for index in range(len(labels))]
    table = axis.table(
        cellText=table_data,
        colLabels=["article", "role", "sections", "claims"],
        loc="center",
        cellLoc="left",
        colLoc="left",
        colWidths=[0.34, 0.36, 0.14, 0.14],
    )
    table.auto_set_font_size(False)
    table.set_fontsize(8.5)
    table.scale(1, 1.65)
    for (row, column), cell in table.get_celld().items():
        cell.set_edgecolor(PALETTE["latent"])
        if row == 0:
            cell.set_facecolor(PALETTE["ink"])
            cell.get_text().set_color("white")
            cell.get_text().set_weight("bold")
        elif column == 0:
            cell.set_facecolor(PALETTE["blue"] if row == 1 else "#EAF2F8")
            if row == 1:
                cell.get_text().set_color("white")
        else:
            cell.set_facecolor("#F7F9FB")
    axis.text(0.5, 0.03, "The matrix records reception and citation pathways; it does not disclose private Fuller corpus text.", ha="center", fontsize=8.5, color=PALETTE["ink"])
    return _save(fig, output_dir, "synergetics_university_matrix.png")


def generate_all_figures(output_dir: str | Path, graph_path: str | Path) -> tuple[Path, ...]:
    output_dir = Path(output_dir)
    graph_path = Path(graph_path)
    manifest_path = private_section_manifest_path(graph_path.parents[1])
    figures = (
        generate_tetrahedron_figure(output_dir),
        generate_observation_atlas_figure(output_dir),
        generate_visibility_matrix_figure(output_dir),
        generate_visibility_statistics_figure(output_dir),
        generate_visibility_cardinality_figure(output_dir),
        generate_invariants_figure(output_dir),
        generate_coordinate_conventions_figure(output_dir),
        generate_channel_mapping_figure(output_dir, graph_path.parent / "mappings/fourfold_channels.yaml"),
        generate_argument_graph_figure(output_dir, graph_path),
        generate_golden_thread_tetrahedron_figure(output_dir, graph_path),
        generate_evidence_matrix_figure(output_dir),
        generate_private_aggregate_figure(output_dir, manifest_path),
        generate_synergetics_university_matrix_figure(output_dir, graph_path.parent / "synergetics_university_ledger.yaml"),
    )
    write_figure_registry(output_dir, manifest_path)
    cover = install_cover_asset(output_dir, graph_path.parents[1] / "assets/fourfold_vision_cover.png")
    return (*figures, cover)
