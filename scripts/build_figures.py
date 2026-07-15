"""Generate all deterministic figures and the browser viewer."""

from pathlib import Path

from fourfold_vision.figures import generate_all_figures
from fourfold_vision.statistics import write_visibility_statistics


ROOT = Path(__file__).resolve().parents[1]


if __name__ == "__main__":
    for path in generate_all_figures(ROOT / "output/figures", ROOT / "data/argument_graph.yaml"):
        print(path)
    print(write_visibility_statistics(ROOT / "output/data/visibility_statistics.json"))
