"""Pinned upstream catalog and local checkout verification."""

from __future__ import annotations

import subprocess
from pathlib import Path

from .evidence import pins_from_manifest
from .models import UpstreamPin


def load_upstream_catalog(path: str | Path) -> tuple[UpstreamPin, ...]:
    """Load the typed upstream catalog without acquiring any source."""

    return pins_from_manifest(path)


def verify_local_checkout(pin: UpstreamPin, checkout: str | Path) -> bool:
    """Return whether a local checkout is exactly at the pinned commit."""

    checkout = Path(checkout)
    if not (checkout / ".git").exists():
        return False
    result = subprocess.run(
        ["git", "-C", str(checkout), "rev-parse", "HEAD"],
        capture_output=True,
        text=True,
        check=False,
    )
    return result.returncode == 0 and result.stdout.strip() == pin.commit

