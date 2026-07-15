"""Run the explicit public-release allowlist and rights gate."""

from pathlib import Path

from fourfold_vision.release import validate_public_release


if __name__ == "__main__":
    root = Path(__file__).resolve().parents[1]
    errors = validate_public_release(root)
    if errors:
        raise SystemExit("\n".join(errors))
    print("public release gate passed")
