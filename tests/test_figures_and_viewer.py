from pathlib import Path

from fourfold_vision.figures import generate_all_figures, validate_figure_registry
from fourfold_vision.viewer import build_viewer


ROOT = Path(__file__).resolve().parents[1]


def test_figures_and_viewer_are_generated(tmp_path: Path) -> None:
    figures = generate_all_figures(tmp_path / "figures", ROOT / "data/argument_graph.yaml")
    assert len(figures) == 13
    assert all(path.exists() and path.stat().st_size > 1000 for path in figures)
    assert figures[-1].name == "fourfold_vision_cover.png"
    assert (tmp_path / "figures/figure_registry.json").exists()
    assert (tmp_path / "figures/visibility_cardinality_sequence.png").exists()
    assert (tmp_path / "figures/synergetics_university_matrix.png").exists()
    assert validate_figure_registry(tmp_path / "figures/figure_registry.json", tmp_path / "figures") == ()
    viewer = build_viewer(tmp_path / "web/index.html")
    content = viewer.read_text(encoding="utf-8")
    assert "Quadray basis" in content
    assert "latent faces" in content
    assert "show Quadray axes" in content
    assert "Face coordinates" in content
    assert "Atlas coverage" in content
    assert "1, 2, or 3" in content
    assert "preset-face-on" in content
    assert "preset-edge" in content
    assert "preset-vertex" in content
