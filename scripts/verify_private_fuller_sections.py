"""Private-only verification of the Fuller section metadata manifest."""

import argparse
from pathlib import Path

from fourfold_vision.upstream_analysis import verify_private_fuller_sections


parser = argparse.ArgumentParser()
parser.add_argument("--checkout", type=Path, required=True)
args = parser.parse_args()
root = Path(__file__).resolve().parents[1]
errors = verify_private_fuller_sections(root, args.checkout)
if errors:
    raise SystemExit("\n".join(errors))
print("private Fuller section manifest passed")
