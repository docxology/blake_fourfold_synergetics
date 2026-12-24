"""Acquire pinned upstream revisions into an ignored local cache."""

from __future__ import annotations

import argparse
import subprocess
from pathlib import Path

from fourfold_vision.upstreams import load_upstream_catalog, verify_local_checkout
from fourfold_vision.evidence import load_yaml


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--include-private", action="store_true", help="also acquire the private Fuller corpus repository")
    parser.add_argument("--dry-run", action="store_true")
    args = parser.parse_args()
    root = Path(__file__).resolve().parents[1]
    cache = root / ".cache/upstreams"
    pins = load_upstream_catalog(root / "data/upstream_manifest.yaml")
    surfaces = {
        record["upstream"]: tuple(record.get("source_paths", []))
        for record in load_yaml(root / "data/upstream_surface_manifest.yaml").get("surfaces", [])
    }
    for pin in pins:
        if pin.source_scope == "private" and not args.include_private:
            print(f"skip private upstream: {pin.name}")
            continue
        checkout = cache / pin.name
        if args.dry_run:
            print(f"would sync {pin.name} at {pin.commit} -> {checkout}")
            continue
        cache.mkdir(parents=True, exist_ok=True)
        if not (checkout / ".git").exists():
            subprocess.run(["git", "clone", "--no-checkout", pin.repository, str(checkout)], check=True)
        subprocess.run(["git", "-C", str(checkout), "fetch", "--all", "--tags"], check=True)
        present = subprocess.run(
            ["git", "-C", str(checkout), "cat-file", "-e", f"{pin.commit}^{{commit}}"],
            capture_output=True,
        )
        if present.returncode != 0:
            # An upstream rewrite can leave a pinned commit unreachable from
            # refs; GitHub still serves it by object id.
            subprocess.run(["git", "-C", str(checkout), "fetch", "origin", pin.commit], check=True)
        subprocess.run(["git", "-C", str(checkout), "checkout", "--detach", pin.commit], check=True)
        if not verify_local_checkout(pin, checkout, surfaces.get(pin.name, ())):
            raise SystemExit(f"checkout verification failed: {pin.name}")
        print(f"synced {pin.name} at {pin.commit}")


if __name__ == "__main__":
    main()
