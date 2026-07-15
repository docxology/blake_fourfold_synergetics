"""Generate all deterministic figures and the browser viewer."""

from pathlib import Path

from fourfold_vision.figures import generate_all_figures


ROOT = Path(__file__).resolve().parents[1]


if __name__ == "__main__":
    for path in generate_all_figures(ROOT / "output/figures", ROOT / "data/argument_graph.yaml"):
        print(path)
