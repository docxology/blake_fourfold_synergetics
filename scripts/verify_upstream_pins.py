"""Verify local upstream manifest structure; network checks are opt-in."""

from __future__ import annotations

import argparse
import subprocess
from pathlib import Path

from fourfold_vision.evidence import load_yaml, validate_upstream_manifest
from fourfold_vision.models import UpstreamPin
from fourfold_vision.upstreams import verify_local_checkout


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--remote", action="store_true", help="also verify public commit pins with git ls-remote")
    parser.add_argument("--local", action="store_true", help="verify any locally acquired checkout against its declared commit")
    parser.add_argument("--strict-local", action="store_true", help="require every declared checkout to be present before verifying")
    args = parser.parse_args()
    root = Path(__file__).resolve().parents[1]
    errors = list(validate_upstream_manifest(root / "data/upstream_manifest.yaml"))
    pins = load_yaml(root / "data/upstream_manifest.yaml").get("upstreams", [])
    if args.local or args.strict_local:
        for pin in pins:
            checkout = root / ".cache/upstreams" / pin["name"]
            if not checkout.exists():
                message = f"local checkout missing: {pin['name']}"
                if args.strict_local:
                    errors.append(message)
                else:
                    print(f"skip {message}")
            elif not verify_local_checkout(UpstreamPin(**pin), checkout):
                errors.append(f"local pin mismatch: {pin['name']}")
    if args.remote:
        for pin in pins:
            if pin["source_scope"] != "public":
                continue
            # Git's exact-object form only asks refs for that object and can
            # return an empty result for a valid commit that is not itself a
            # ref. Inspect the advertised refs instead.
            result = subprocess.run(["git", "ls-remote", pin["repository"]], capture_output=True, text=True, check=False)
            if result.returncode != 0 or pin["commit"] not in result.stdout:
                errors.append(f"remote pin not found: {pin['name']}")
    if errors:
        raise SystemExit("\n".join(errors))
    print("upstream pins passed")


if __name__ == "__main__":
    main()
