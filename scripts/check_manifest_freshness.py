"""Fail when the tracked public-release manifest drifts from a clean checkout."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path
import subprocess

from fourfold_vision.evidence import load_yaml
from fourfold_vision.release import _matches, validate_public_release


ROOT = Path(__file__).resolve().parents[1]
MANIFEST = "output/reports/public_release_manifest.json"
KEEP_SELF = {MANIFEST}


def main() -> None:
    manifest = json.loads((ROOT / MANIFEST).read_text(encoding="utf-8"))
    config = load_yaml(ROOT / "data/public_release_allowlist.yaml")
    tracked = subprocess.run(
        ["git", "-C", str(ROOT), "ls-files"],
        capture_output=True,
        text=True,
        check=True,
    ).stdout.splitlines()
    expected = {
        relative: hashlib.sha256((ROOT / relative).read_bytes()).hexdigest()
        for relative in tracked
        if relative not in KEEP_SELF
        and not _matches(relative, config["exclude"])
        and _matches(relative, config["include"])
    }
    recorded = {record["path"]: record["sha256"] for record in manifest["allowed_files"]}
    # A digest inventory alone cannot establish the rendered content's rights.
    errors = list(validate_public_release(ROOT, write_manifest=False))
    if manifest.get("status") != "pass" or manifest.get("errors"):
        errors.append("public release manifest is not marked pass")
    for relative, digest in expected.items():
        if relative not in recorded:
            errors.append(f"manifest missing tracked file: {relative}")
        elif recorded[relative] != digest:
            errors.append(f"manifest hash drift: {relative}")
    for relative in sorted(set(recorded) - set(expected)):
        errors.append(f"manifest lists non-tracked entry: {relative}")
    if errors:
        raise SystemExit("\n".join(errors))
    print(f"public release manifest matches {len(expected)} tracked files")


if __name__ == "__main__":
    main()
