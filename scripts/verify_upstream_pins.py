"""Verify local upstream manifest structure; network checks are opt-in."""

from __future__ import annotations

import argparse
import subprocess
from pathlib import Path

from fourfold_vision.evidence import load_yaml, validate_upstream_manifest
from fourfold_vision.models import UpstreamPin
from fourfold_vision.upstreams import verify_local_checkout


def verify_remote_pin(repository: str, commit: str) -> str | None:
    """Confirm a public pin against a remote without fetching objects.

    ``git ls-remote`` only advertises ref *tips*, so a valid pinned commit that
    is an ancestor of a branch legitimately does not appear in its output.
    Flagging such a commit as "not found" (the previous behavior) is silently
    wrong. We therefore only fail on an unreachable remote, and otherwise report
    a non-tip pin as *unverified* — with an explicit note about the ls-remote
    limitation — rather than as missing.

    Returns an error string when the remote is unreachable, else None.
    """

    result = subprocess.run(
        ["git", "ls-remote", repository], capture_output=True, text=True, check=False
    )
    if result.returncode != 0:
        return f"remote repository is unreachable: {repository}"
    advertised = {line.split("\t", 1)[0] for line in result.stdout.splitlines() if line.strip()}
    if commit not in advertised:
        print(
            f"note: pin {commit[:12]} is not an advertised ref tip of {repository}; "
            "git ls-remote can only confirm tips, so this pin is unverified "
            "remotely (use --local to verify against an acquired checkout)"
        )
    return None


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
            error = verify_remote_pin(pin["repository"], pin["commit"])
            if error:
                errors.append(f"{error} ({pin['name']})")
    if errors:
        raise SystemExit("\n".join(errors))
    print("upstream pins passed")


if __name__ == "__main__":
    main()
