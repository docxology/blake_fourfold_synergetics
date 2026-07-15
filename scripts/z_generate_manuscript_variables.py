#!/usr/bin/env python3
"""Generate, persist, and inject the manuscript variable map."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
TEMPLATE_ROOT = PROJECT_ROOT.parents[2] / "template"
sys.path.insert(0, str(PROJECT_ROOT))
sys.path.insert(0, str(TEMPLATE_ROOT))


def main() -> int:
    parser = argparse.ArgumentParser(description="Hydrate Fourfold Vision manuscript tokens")
    parser.add_argument("--allow-draft", action="store_true", help="accepted for template workflow compatibility")
    args = parser.parse_args()
    del args

    from infrastructure.rendering.manuscript_injection import write_resolved_manuscript_tree

    from fourfold_vision.manuscript_variables import (
        generate_variables,
        manuscript_tokens,
        save_variables,
        unresolved_tokens,
    )
    from fourfold_vision.upstream_analysis import write_upstream_analysis

    write_upstream_analysis(PROJECT_ROOT)
    variables = generate_variables(PROJECT_ROOT)
    missing = manuscript_tokens(PROJECT_ROOT) - set(variables)
    if missing:
        raise SystemExit("No generated values for: " + ", ".join(sorted(missing)))
    output_data = save_variables(variables, PROJECT_ROOT / "output/data/manuscript_variables.json")
    output_dir = write_resolved_manuscript_tree(PROJECT_ROOT, variables)
    unresolved = unresolved_tokens(output_dir)
    if unresolved:
        raise SystemExit("Unresolved hydrated tokens: " + ", ".join(sorted(unresolved)))
    print(output_data)
    print(output_dir)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
