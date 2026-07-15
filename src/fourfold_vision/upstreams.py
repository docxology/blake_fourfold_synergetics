"""Pinned upstream catalog and local checkout verification."""

from __future__ import annotations

import subprocess
import fnmatch
from pathlib import Path
from typing import Iterable

from .evidence import pins_from_manifest
from .models import UpstreamPin


def load_upstream_catalog(path: str | Path) -> tuple[UpstreamPin, ...]:
    """Load the typed upstream catalog without acquiring any source."""

    return pins_from_manifest(path)


def _run(checkout: Path, arguments: list[str]) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        ["git", "-C", str(checkout), *arguments],
        capture_output=True,
        text=True,
        check=False,
    )


def verify_local_checkout(
    pin: UpstreamPin,
    checkout: str | Path,
    selected_paths: Iterable[str] = (),
) -> bool:
    """Return whether a checkout is clean, pinned, and surface-identical.

    Verification is deliberately fail-closed: a matching ``HEAD`` is not
    enough when a tracked adapter file has been edited, an untracked payload is
    present, or a nested repository/submodule has drifted.
    """

    checkout = Path(checkout)
    if not (checkout / ".git").exists():
        return False
    result = _run(checkout, ["rev-parse", "HEAD"])
    if result.returncode != 0 or result.stdout.strip() != pin.commit:
        return False
    status = _run(checkout, ["status", "--porcelain", "--untracked-files=all"])
    if status.returncode != 0 or status.stdout.strip():
        return False
    submodules = _run(checkout, ["ls-files", "-s"])
    if submodules.returncode != 0 or any(line.startswith("160000 ") for line in submodules.stdout.splitlines()):
        return False
    selected = tuple(selected_paths)
    if not selected:
        return True
    tree = _run(checkout, ["ls-tree", "-r", "--name-only", pin.commit])
    if tree.returncode != 0:
        return False
    available = tuple(tree.stdout.splitlines())
    expanded: set[str] = set()
    for pattern in selected:
        matches = [path for path in available if fnmatch.fnmatch(path, pattern)]
        if not matches:
            return False
        expanded.update(matches)
    for relative in expanded:
        pinned = _run(checkout, ["rev-parse", f"{pin.commit}:{relative}"])
        working = _run(checkout, ["hash-object", relative])
        if pinned.returncode != 0 or working.returncode != 0 or pinned.stdout.strip() != working.stdout.strip():
            return False
    return True
