#!/usr/bin/env python3
"""Generate, persist, and inject the manuscript variable map."""

from __future__ import annotations

import argparse
import os
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
#: The sibling template checkout.  Local checkouts keep the sidecar layout; an
#: environment that checks the template out elsewhere (CI checks it out beside
#: the project) declares it through ``FOURFOLD_TEMPLATE_ROOT``, so the
#: declaration lives in one place and the default stays unchanged.
TEMPLATE_ROOT = Path(
    os.environ.get("FOURFOLD_TEMPLATE_ROOT") or PROJECT_ROOT.parent.parent.parent / "template"
)
sys.path.insert(0, str(PROJECT_ROOT))
sys.path.insert(0, str(TEMPLATE_ROOT))


def require_healthy_upstream(analysis_path: Path) -> None:
    """Refuse to hydrate the manuscript from a degraded upstream analysis.

    Without this gate a degraded environment (missing checkouts, unexecuted
    adapters — surfacing as sentinels like QUADCRAFT_CHECKS=0 or
    SYNERGETICS_VOLUME_RATIO='unavailable') would hydrate placeholder numbers
    straight into published prose. We reuse the existing
    ``validate_upstream_analysis`` contract and fail loudly on any error.
    """

    from fourfold_vision.upstream_analysis import validate_upstream_analysis

    errors = validate_upstream_analysis(analysis_path)
    if errors:
        raise SystemExit(
            "Refusing to hydrate manuscript: upstream analysis is degraded or "
            "unavailable:\n  - " + "\n  - ".join(errors)
        )


def main() -> int:
    parser = argparse.ArgumentParser(description="Hydrate Fourfold Vision manuscript tokens")
    parser.add_argument("--allow-draft", action="store_true", help="accepted for template workflow compatibility")
    args = parser.parse_args()
    del args

    if not TEMPLATE_ROOT.is_dir():
        raise SystemExit(
            f"template sibling not found at {TEMPLATE_ROOT}; "
            "check it out there or declare FOURFOLD_TEMPLATE_ROOT"
        )

    from infrastructure.rendering.manuscript_injection import write_resolved_manuscript_tree

    from fourfold_vision.manuscript_variables import (
        generate_variables,
        mark_fixture_preview,
        manuscript_tokens,
        save_variables,
        unresolved_tokens,
    )
    from fourfold_vision.render_evidence import write_render_evidence
    from fourfold_vision.upstream_analysis import write_upstream_analysis

    analysis_path = write_upstream_analysis(PROJECT_ROOT)
    require_healthy_upstream(analysis_path)
    variables = generate_variables(PROJECT_ROOT)
    missing = manuscript_tokens(PROJECT_ROOT) - set(variables)
    if missing:
        raise SystemExit("No generated values for: " + ", ".join(sorted(missing)))
    output_data = save_variables(variables, PROJECT_ROOT / "output/data/manuscript_variables.json")
    write_render_evidence(PROJECT_ROOT)
    output_dir = write_resolved_manuscript_tree(PROJECT_ROOT, variables)
    if variables["FULLER_PREVIEW_NOTE"]:
        mark_fixture_preview(output_dir / "config.yaml")
    unresolved = unresolved_tokens(output_dir)
    if unresolved:
        raise SystemExit("Unresolved hydrated tokens: " + ", ".join(sorted(unresolved)))
    print(output_data)
    print(output_dir)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
