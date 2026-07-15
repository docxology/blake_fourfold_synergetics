"""Build the deterministic upstream and local-fonds analysis artifact."""

from pathlib import Path

from fourfold_vision.upstream_analysis import write_upstream_analysis


if __name__ == "__main__":
    root = Path(__file__).resolve().parents[1]
    print(write_upstream_analysis(root))
