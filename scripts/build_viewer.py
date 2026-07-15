"""Build the dependency-free interactive viewer."""

from pathlib import Path

from fourfold_vision.viewer import build_viewer


if __name__ == "__main__":
    path = build_viewer(Path(__file__).resolve().parents[1] / "output/web/fourfold_viewer.html")
    print(path)
