"""Fail-closed public-release selection and manifest generation."""

from __future__ import annotations

import fnmatch
import json
from pathlib import Path
import subprocess
from typing import Any

from .evidence import load_yaml, sha256_file, validate_rights_gate


def _matches(path: str, patterns: list[str]) -> bool:
    return any(fnmatch.fnmatch(path, pattern) for pattern in patterns)


def _tracked_files(root: Path) -> set[str] | None:
    if not (root / ".git").exists():
        return None
    listing = subprocess.run(
        ["git", "-C", str(root), "ls-files"], capture_output=True, text=True, check=False
    )
    if listing.returncode != 0:
        return None
    return {line for line in listing.stdout.splitlines() if line}


def _candidate_files(root: Path) -> tuple[list[Path], set[str] | None]:
    tracked = _tracked_files(root)
    result: set[Path] = set()
    if tracked is not None:
        result.update(root / line for line in tracked)
    result.update(path for path in (root / "output").rglob("*") if path.is_file())
    ignored_roots = {".git", ".venv", ".cache", ".pytest_cache", "build", "dist", "htmlcov"}
    result.update(
        path
        for path in root.rglob("*")
        if path.is_file()
        and path.name not in {".coverage", ".DS_Store"}
        and path.suffix not in {".pyc", ".log"}
        and "__pycache__" not in path.relative_to(root).parts
        and not any(part.endswith(".egg-info") for part in path.relative_to(root).parts)
        and not any(part in ignored_roots for part in path.relative_to(root).parts)
    )
    return sorted(result), tracked


def validate_public_release(
    project_root: str | Path,
    allowlist_path: str | Path | None = None,
    manifest_path: str | Path | None = None,
    write_manifest: bool = True,
) -> tuple[str, ...]:
    """Validate a rights-safe public selection without mutating source data."""

    root = Path(project_root)
    allowlist_path = Path(allowlist_path or root / "data/public_release_allowlist.yaml")
    config = load_yaml(allowlist_path)
    include = [str(pattern) for pattern in config.get("include", [])]
    exclude = [str(pattern) for pattern in config.get("exclude", [])]
    manifest_path = Path(manifest_path or root / "output/reports/public_release_manifest.json")
    try:
        manifest_relative = manifest_path.relative_to(root).as_posix()
    except ValueError:
        manifest_relative = ""
    errors: list[str] = []
    if config.get("schema_version") != 1:
        errors.append("public release allowlist must use schema_version 1")
    candidates, tracked = _candidate_files(root)
    allowed: list[Path] = []
    excluded: list[str] = []
    for path in candidates:
        try:
            relative = path.relative_to(root).as_posix()
        except ValueError:
            continue
        # The manifest must not hash itself: doing so would make every release
        # manifest stale immediately after it is written.
        if relative == manifest_relative:
            excluded.append(relative)
            continue
        if path.is_symlink():
            errors.append(f"public release cannot contain symlink: {relative}")
        if _matches(relative, exclude):
            excluded.append(relative)
            continue
        if not _matches(relative, include):
            errors.append(f"tracked/generated file is outside public release allowlist: {relative}")
            continue
        allowed.append(path)
        lowered = relative.lower()
        if any(token in lowered for token in ("scraped", "provider_payload", "raw_payload")):
            errors.append(f"public release path appears to contain a raw/provider payload: {relative}")
    if not allowed:
        errors.append("public release allowlist selected no files")
    rights_path = root / "data/rights_matrix.yaml"
    if rights_path.exists():
        errors.extend(
            validate_rights_gate(
                rights_path,
                public_release=True,
                excluded_ids=config.get("excluded_rights_ids", []),
            )
        )
    registry_path = root / "output/figures/figure_registry.json"
    if registry_path.exists():
        try:
            registry = json.loads(registry_path.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError) as error:
            errors.append(f"figure registry unreadable: {error}")
        else:
            if not isinstance(registry, dict):
                errors.append("figure registry must be a mapping")
            else:
                public_pngs = {
                    str(record.get("filename"))
                    for record in registry.values()
                    if isinstance(record, dict)
                }
                public_pngs.add("fourfold_vision_cover.png")
                for path in allowed:
                    if path.suffix.lower() == ".png" and path.parent.name == "figures" and path.name not in public_pngs:
                        errors.append(f"public release figure has no registry membership: {path.name}")
    # The tracked manifest is a deterministic inventory of the checkout, so the
    # freshness gate can verify it before any build runs. Generated build
    # outputs are still audited above, but they are not recorded here.
    manifest_files = [
        path
        for path in allowed
        if tracked is None or path.relative_to(root).as_posix() in tracked
    ]
    document: dict[str, Any] = {
        "schema_version": 1,
        "release_name": config.get("release_name"),
        "audit_date": str(config.get("audit_date")),
        "status": "failed" if errors else "pass",
        "allowed_files": [
            {"path": path.relative_to(root).as_posix(), "sha256": sha256_file(path), "license": "project-rights-policy"}
            for path in manifest_files
            if path.is_file()
        ],
        "excluded_files": sorted(set(excluded)),
        "exclusions_policy": config.get("rights_policy"),
        "errors": errors,
    }
    if write_manifest:
        manifest_path.parent.mkdir(parents=True, exist_ok=True)
        manifest_path.write_text(json.dumps(document, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    return tuple(errors)
