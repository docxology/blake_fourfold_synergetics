"""Deterministic publication figures for the geometry and evidence atlas."""

from __future__ import annotations

import json
import shutil
from pathlib import Path
from typing import Iterable

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, Polygon
from mpl_toolkits.mplot3d.art3d import Poly3DCollection

from .argument_graph import load_argument_graph
from .evidence import load_yaml
from .geometry import FACE_VERTICES, TetrahedronModel, build_fourfold_atlas
from .statistics import compute_visibility_statistics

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
    ("fig:fourfold_tetrahedron", "fourfold_tetrahedron.png", "Formal tetrahedral model: four indexed faces, with color used as a computational identifier rather than a Blakean category."),
    ("fig:observation_atlas", "observation_atlas.png", "Four partial orthographic camera frames whose coordinated union covers the four indexed faces without making any one frame complete."),
    ("fig:visibility_matrix", "visibility_matrix.png", "Binary visibility matrix: each row is a partial camera frame; completeness appears only in the union across rows."),
    ("fig:visibility_statistics", "visibility_statistics.png", "Deterministic camera-space diagnostic: a finite Fibonacci-sphere sample classifies one, two, or three visible faces, never four; this is not a model of human visual probability."),
    ("fig:quadray_invariants", "quadray_invariants.png", "Computational gate for the formal bridge: tetrahedral structure, exact volume, round-trip normalization, and the partial-view negative control."),
    ("fig:coordinate_conventions", "coordinate_conventions.png", "Declared coordinate and volume conventions: the local rational model, Symergetics IVM units, and the QuadCraft browser reference are related but not silently equated."),
    ("fig:fourfold_channels", "fourfold_channels.png", "Project-level interpretive channels—Vision, Imagination, Relation, and Totality—kept distinct from formal face indices."),
    ("fig:golden_thread", "golden_thread_graph.png", "The selected golden-thread path through a larger source-backed graph of claims, tensions, formalizations, and release limits."),
    ("fig:blake_evidence_matrix", "blake_evidence_matrix.png", "Substantive roles of the prior Blake portfolio, showing how comparison, perception, closure, value, and provenance enter the present argument."),
    ("fig:fuller_section_aggregate", "fuller_section_aggregate.png", "Rights-safe aggregate of private Fuller section metadata; byte-size traces identify records but disclose no private text."),
)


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


def write_figure_registry(output_dir: str | Path) -> Path:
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
                "deterministic": True,
                "palette": "Wong-2011",
                "accessibility_note": caption,
                "epistemic_status": "formal_or_software" if label.startswith("fig:") and label not in {"fig:fourfold_channels", "fig:golden_thread", "fig:blake_evidence_matrix", "fig:fuller_section_aggregate"} else "interpretive_or_evidence_surface",
            },
        }
        for index, (label, filename, caption) in enumerate(FIGURE_SPECS)
    }
    path = output_dir / "figure_registry.json"
    path.write_text(json.dumps(registry, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    return path


def validate_figure_registry(registry_path: str | Path, output_dir: str | Path) -> tuple[str, ...]:
    """Fail closed when a registry points at missing or non-deterministic figures."""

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
        if record.get("caption") != caption:
            errors.append(f"figure registry caption mismatch: {label}")
        if record.get("label") != label:
            errors.append(f"figure registry label mismatch: {label}")
        if record.get("metadata", {}).get("deterministic") is not True:
            errors.append(f"figure is not marked deterministic: {label}")
        figure_path = output_dir / filename
        if not figure_path.is_file() or figure_path.stat().st_size <= 1000:
            errors.append(f"figure artifact missing or too small: {filename}")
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
    axis.set_title("Formal tetrahedral basis\n(one perspective remains partial)")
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
    fig.suptitle("Partial perspective views and the complete four-face atlas", fontsize=14)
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

    statistics = compute_visibility_statistics(samples=720)
    distribution = statistics.distribution
    labels = ["0", "1", "2", "3", "4"]
    colors = [PALETTE["latent"], PALETTE["blue"], PALETTE["orange"], PALETTE["green"], PALETTE["red"]]
    fig, axis = plt.subplots(figsize=(7.4, 4.2))
    bars = axis.bar(labels, [distribution[index] for index in range(5)], color=colors, edgecolor=PALETTE["ink"])
    axis.set_xlabel("number of indexed faces classified visible")
    axis.set_ylabel("camera directions (n=720)")
    axis.set_title("Camera-space diagnostic: no sampled frame exposes four faces")
    axis.set_ylim(0, max(distribution.values()) * 1.2)
    for bar, face_count in zip(bars, range(5)):
        count = distribution[face_count]
        fraction = count / statistics.samples
        axis.text(bar.get_x() + bar.get_width() / 2, count + statistics.samples * 0.02, f"{count}\n({fraction:.1%})", ha="center", va="bottom", fontsize=8)
    axis.text(0.5, -0.23, "Fibonacci-sphere midpoints; formal classifier only, not a human-vision probability model.", transform=axis.transAxes, ha="center", fontsize=8.5, color=PALETTE["ink"])
    fig.tight_layout()
    return _save(fig, output_dir, "visibility_statistics.png")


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
            "historical_gap": "historical\ngap",
            "value_fracture": "value\nfracture",
            "private_boundary": "private\nboundary",
        }
    )
    positions = {node_id: (index, 0.0) for index, node_id in enumerate(graph.golden_thread)}
    branches = [node_id for node_id in graph.nodes if node_id not in positions]
    for index, node_id in enumerate(branches):
        positions[node_id] = (index + 0.5, -1.35)
    for edge in graph.edges:
        if edge.source not in positions or edge.target not in positions:
            continue
        color = PALETTE["red"] if edge.source in graph.golden_thread and edge.target in graph.golden_thread else PALETTE["latent"]
        axis.annotate("", xy=positions[edge.target], xytext=positions[edge.source], arrowprops={"arrowstyle": "->", "lw": 1.6, "color": color, "alpha": 0.9})
    for node_id, node in graph.nodes.items():
        x, y = positions[node_id]
        axis.scatter([x], [y], s=900, color=PALETTE["blue"] if node_id in graph.golden_thread else PALETTE["latent"], edgecolor=PALETTE["ink"], zorder=3)
        axis.text(x, y, display_labels[node_id], ha="center", va="center", fontsize=7.5, color="white" if node_id in graph.golden_thread else PALETTE["ink"])
    axis.set_xlim(-0.7, max(len(graph.golden_thread), len(branches)) - 0.3)
    axis.set_ylim(-1.85, 0.6)
    axis.axis("off")
    axis.set_title("Golden thread: a readable path through a radiating argument graph")
    axis.text(0.5, -0.14, "Blue nodes and orange edges = selected golden thread; pale nodes and edges = retained branches, tensions, and release limits.", transform=axis.transAxes, ha="center", va="top", fontsize=9, color=PALETTE["ink"])
    return _save(fig, output_dir, "golden_thread_graph.png")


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
        manifest_path = output_dir.parents[1] / "data/fuller_section_manifest.yaml"
    manifest = load_yaml(manifest_path)
    sections = manifest.get("sections", [])
    section_ids = [str(section["id"]).removeprefix("section_") for section in sections]
    values = [float(section.get("size_bytes", 0)) / 1000.0 for section in sections]
    fig, axis = plt.subplots(figsize=(8, 4))
    axis.plot(section_ids, values, marker="o", color=PALETTE["green"], linewidth=2)
    axis.fill_between(range(len(values)), values, color=PALETTE["green"], alpha=0.15)
    axis.set_title("Rights-safe Fuller section metadata aggregate")
    axis.set_xlabel("section identifier")
    axis.set_ylabel("manifested blob size (kB)")
    axis.grid(axis="y", alpha=0.25)
    fig.tight_layout()
    return _save(fig, output_dir, "fuller_section_aggregate.png")


def generate_all_figures(output_dir: str | Path, graph_path: str | Path) -> tuple[Path, ...]:
    output_dir = Path(output_dir)
    graph_path = Path(graph_path)
    figures = (
        generate_tetrahedron_figure(output_dir),
        generate_observation_atlas_figure(output_dir),
        generate_visibility_matrix_figure(output_dir),
        generate_visibility_statistics_figure(output_dir),
        generate_invariants_figure(output_dir),
        generate_coordinate_conventions_figure(output_dir),
        generate_channel_mapping_figure(output_dir, graph_path.parent / "mappings/fourfold_channels.yaml"),
        generate_argument_graph_figure(output_dir, graph_path),
        generate_evidence_matrix_figure(output_dir),
        generate_private_aggregate_figure(output_dir, graph_path.parent / "fuller_section_manifest.yaml"),
    )
    write_figure_registry(output_dir)
    cover = install_cover_asset(output_dir, graph_path.parents[1] / "assets/fourfold_vision_cover.png")
    return (*figures, cover)
