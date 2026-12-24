"""Executable, rights-aware analysis of the pinned upstream surfaces."""

from __future__ import annotations

import ast
from collections import Counter
import hashlib
import json
import os
from pathlib import Path
import re
import subprocess
import sys
from typing import Any, Iterable

from .evidence import fuller_manifest_is_synthetic, load_yaml, private_section_manifest_path


def _sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def _git_head(path: Path) -> str | None:
    if not (path / ".git").exists():
        return None
    result = subprocess.run(
        ["git", "-C", str(path), "rev-parse", "HEAD"],
        capture_output=True,
        text=True,
        check=False,
    )
    return result.stdout.strip() if result.returncode == 0 else None


def _git_clean(path: Path) -> bool | None:
    if not (path / ".git").exists():
        return None
    status = subprocess.run(
        ["git", "-C", str(path), "status", "--porcelain", "--untracked-files=all"],
        capture_output=True,
        text=True,
        check=False,
    )
    submodules = subprocess.run(
        ["git", "-C", str(path), "ls-files", "-s"],
        capture_output=True,
        text=True,
        check=False,
    )
    return (
        status.returncode == 0
        and submodules.returncode == 0
        and not status.stdout.strip()
        and not any(line.startswith("160000 ") for line in submodules.stdout.splitlines())
    )


def _git_blob_sha(checkout: Path, relative_path: str, revision: str | None = None) -> str | None:
    command = ["git", "-C", str(checkout), "rev-parse", f"{revision}:{relative_path}"] if revision else ["git", "-C", str(checkout), "hash-object", relative_path]
    result = subprocess.run(
        command,
        capture_output=True,
        text=True,
        check=False,
    )
    return result.stdout.strip() if result.returncode == 0 else None


def _git_content_sha256(checkout: Path, relative_path: str, revision: str | None = None) -> str | None:
    if revision:
        result = subprocess.run(
            ["git", "-C", str(checkout), "show", f"{revision}:{relative_path}"],
            capture_output=True,
            check=False,
        )
        if result.returncode != 0:
            return None
        return hashlib.sha256(result.stdout).hexdigest()
    path = checkout / relative_path
    return _sha256(path) if path.is_file() else None


def _python_inventory(path: Path, selected: Iterable[str]) -> dict[str, Any]:
    selected = tuple(selected)
    if not path.exists():
        return {"available": False, "symbols": [], "top_level_definitions": 0}
    tree = ast.parse(path.read_text(encoding="utf-8"), filename=str(path))
    definitions = {
        node.name
        for node in tree.body
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef))
    }
    return {
        "available": True,
        "symbols": [name for name in selected if name in definitions],
        "missing_symbols": [name for name in selected if name not in definitions],
        "top_level_definitions": len(definitions),
        "sha256": _sha256(path),
    }


def _run_json(command: list[str], *, env: dict[str, str] | None = None, cwd: Path | None = None) -> dict[str, Any] | None:
    result = subprocess.run(command, capture_output=True, text=True, check=False, env=env, cwd=cwd)
    if result.returncode != 0:
        return None
    try:
        value = json.loads(result.stdout)
    except json.JSONDecodeError:
        return None
    return value if isinstance(value, dict) else None


def _quadmath_execution(checkout: Path) -> dict[str, Any]:
    source = checkout / "src"
    if not source.exists():
        return {"available": False, "executed": False}
    script = """
import json
import numpy as np
from quadray import Quadray, DEFAULT_EMBEDDING, integer_tetra_volume, ace_tetravolume_5x5, to_xyz, quadray_from_xyz
from information import fisher_information_quadray
p0 = Quadray(0, 0, 0, 0)
p1 = Quadray(2, 1, 0, 1)
p2 = Quadray(2, 1, 1, 0)
p3 = Quadray(2, 0, 1, 1)
xyz = to_xyz(p1, DEFAULT_EMBEDDING)
recovered = quadray_from_xyz(*xyz, DEFAULT_EMBEDDING)
fc, fq = fisher_information_quadray(np.eye(3))
print(json.dumps({
    "integer_tetra_volume": integer_tetra_volume(p0, p1, p2, p3),
    "ace_tetravolume_5x5": ace_tetravolume_5x5(p0, p1, p2, p3),
    "cartesian_round_trip": recovered.normalize().as_tuple() == p1.normalize().as_tuple(),
    "fisher_shape": list(fc.shape),
    "fisher_quadray_shape": list(fq.shape),
}))
"""
    env = os.environ.copy()
    env["PYTHONPATH"] = str(source) + os.pathsep + env.get("PYTHONPATH", "")
    env["PYTHONDONTWRITEBYTECODE"] = "1"
    value = _run_json([sys.executable, "-c", script], env=env)
    return {"available": True, "executed": value is not None, **(value or {})}


def _symergetics_execution(checkout: Path) -> dict[str, Any]:
    if not (checkout / "symergetics").exists():
        return {"available": False, "executed": False}
    script = """
import json
from symergetics.geometry.polyhedra import create_unit_tetrahedron, create_octahedron, create_cuboctahedron, VOLUME_RATIOS
tetra = create_unit_tetrahedron()
octa = create_octahedron()
cubo = create_cuboctahedron()
print(json.dumps({
    "tetrahedron_volume": tetra.volume(),
    "octahedron_volume": octa.volume(),
    "cuboctahedron_volume": cubo.volume(),
    "volume_ratios": {"tetrahedron": VOLUME_RATIOS["tetrahedron"], "octahedron": VOLUME_RATIOS["octahedron"], "cuboctahedron": VOLUME_RATIOS["cuboctahedron"]},
}))
"""
    env = os.environ.copy()
    env["PYTHONPATH"] = str(checkout) + os.pathsep + env.get("PYTHONPATH", "")
    env["PYTHONDONTWRITEBYTECODE"] = "1"
    value = _run_json([sys.executable, "-c", script], env=env)
    return {"available": True, "executed": value is not None, **(value or {})}


def _quadcraft_execution(checkout: Path) -> dict[str, Any]:
    synergetics = checkout / "games/4d_generic/synergetics.js"
    projection = checkout / "games/4d_generic/projection.js"
    quadray = checkout / "games/4d_generic/quadray.js"
    if not synergetics.exists():
        return {"available": False, "executed": False, "projection_module": projection.exists()}
    script = """
const {SYNERGETICS, verifyGeometricIdentities} = require(process.argv[1]);
const report = verifyGeometricIdentities();
console.log(JSON.stringify({
  all_passed: report.allPassed,
  checks: report.checks.length,
  passed_checks: report.checks.filter((check) => check.passed).length,
  constants: {tetra: SYNERGETICS.TETRA_VOL, octa: SYNERGETICS.OCTA_VOL, cubocta: SYNERGETICS.CUBO_VOL, s3: SYNERGETICS.S3}
}));
"""
    value = _run_json(["node", "-e", script, str(synergetics)], cwd=synergetics.parent)
    result: dict[str, Any] = {
        "available": True,
        "executed": value is not None,
        "projection_module": projection.exists(),
        "quadray_module": quadray.exists(),
    }
    if value is not None:
        result.update(value)
    return result


def _surface_report(checkout: Path, surface: dict[str, Any], revision: str | None = None) -> dict[str, Any]:
    paths = []
    checksums: dict[str, str] = {}
    for relative in surface.get("source_paths", []):
        path = checkout / relative
        record = {"path": relative, "available": path.exists()}
        if path.exists() and path.is_file():
            record["bytes"] = path.stat().st_size
            record["sha256"] = _sha256(path)
            if revision:
                record["pinned_sha256"] = _git_content_sha256(checkout, relative, revision)
                record["content_matches_pin"] = record["sha256"] == record["pinned_sha256"]
            else:
                # No commit pin is declared for this surface, so there is nothing
                # to compare the working file against. Reporting the file's own
                # sha256 as the "pin" would make content_matches_pin trivially
                # True; instead we report the absence of a pin explicitly.
                record["pinned_sha256"] = None
                record["content_matches_pin"] = None
            checksums[relative] = record["sha256"]
        paths.append(record)
    symbol_status = {}
    for symbol in surface.get("api_symbols", []):
        pattern = re.compile(r"\b" + re.escape(str(symbol)) + r"\b")
        symbol_status[symbol] = any(
            pattern.search((checkout / relative).read_text(encoding="utf-8", errors="ignore"))
            for relative in surface.get("source_paths", [])
            if (checkout / relative).is_file()
        )
    return {
        "source_paths": paths,
        "api_symbols": list(surface.get("api_symbols", [])),
        "symbol_status": symbol_status,
        "missing_symbols": sorted(symbol for symbol, present in symbol_status.items() if not present),
        "checksums": checksums,
        "selected_tree_hashes": {
            record["path"]: {
                "working_sha256": record.get("sha256"),
                "pinned_sha256": record.get("pinned_sha256"),
                "matches": record.get("content_matches_pin", False),
            }
            for record in paths
            if record.get("available")
        },
        "missing_paths": [record["path"] for record in paths if not record.get("available")],
    }


def _blake_report(checkout: Path) -> dict[str, Any]:
    target_path = checkout / "blake/corpus/canonical_target.json"
    if not target_path.exists():
        return {"available": False}
    document = json.loads(target_path.read_text(encoding="utf-8"))
    schema = document.get("schema", [])
    records = [dict(zip(schema, row)) for row in document.get("entries", [])]
    categories = Counter(str(record.get("category", "unknown")) for record in records)
    work_types = Counter(str(record.get("work_type", "unknown")) for record in records)
    return {
        "available": True,
        "profile": document.get("profile"),
        "version": document.get("version"),
        "target_count": len(records),
        "category_count": len(categories),
        "category_counts": dict(sorted(categories.items())),
        "work_type_counts": dict(sorted(work_types.items())),
        "expected_text_count": sum(bool(record.get("expected_text")) for record in records),
        "expected_image_count": sum(int(record.get("expected_images") or 0) for record in records),
        "sha256": _sha256(target_path),
    }


def _fonds_report(root: Path) -> dict[str, Any]:
    document = load_yaml(root / "data/fonds_manifest.yaml")
    records = []
    for fond in document.get("fonds", []):
        declared = Path(str(fond["path_or_repository"]))
        path = declared if declared.is_absolute() else root / declared
        readme = path / "README.md"
        records.append({
            "id": fond["id"],
            "kind": fond["kind"],
            "available": path.exists(),
            "readme_bytes": readme.stat().st_size if readme.exists() else 0,
            "citation_keys": list(fond.get("citation_keys", [])),
            "source_scope": fond.get("source_scope"),
        })
    return {"count": len(records), "available_count": sum(bool(record["available"]) for record in records), "records": records}


def _manifest_source(root: Path, manifest_path: Path) -> str:
    """Name the section manifest a report read, relative to the project root."""
    return (
        manifest_path.relative_to(root).as_posix()
        if manifest_path.is_relative_to(root)
        else str(manifest_path)
    )


def _private_report(root: Path, checkout: Path, expected_commit: str | None) -> dict[str, Any]:
    manifest_path = private_section_manifest_path(root)
    document = load_yaml(manifest_path)
    sections = document.get("sections", [])
    sizes = [int(section.get("size_bytes", 0)) for section in sections]
    checkout_available = checkout.exists() and (checkout / ".git").exists()
    hash_matches = 0
    metadata_checked = 0
    selected_tree_hashes: dict[str, str | None] = {}
    if checkout_available:
        for section in sections:
            relative = str(section.get("path", ""))
            file_path = checkout / relative
            if not file_path.is_file():
                continue
            metadata_checked += 1
            selected_tree_hashes[str(section.get("id"))] = _git_blob_sha(checkout, relative, expected_commit)
            if file_path.stat().st_size == int(section.get("size_bytes", 0)) and _git_blob_sha(checkout, relative) == section.get("blob_sha"):
                hash_matches += 1
    return {
        "manifest_path": _manifest_source(root, manifest_path),
        "synthetic": fuller_manifest_is_synthetic(manifest_path, document),
        "manifest_sha256": _sha256(manifest_path),
        "private": bool(document.get("private")),
        "release": document.get("release"),
        "source_commit": document.get("source_commit"),
        "checkout_available": checkout_available,
        "checkout_head": _git_head(checkout),
        "checkout_clean": _git_clean(checkout),
        "expected_commit": expected_commit,
        "pin_matches": (_git_head(checkout) == expected_commit) if checkout_available and expected_commit else None,
        "metadata_checked": metadata_checked,
        "metadata_matches": hash_matches,
        "section_count": len(sections),
        "total_size_bytes": sum(sizes),
        "max_size_bytes": max(sizes, default=0),
        "section_ids": [section.get("id") for section in sections],
        "metadata_fields": ["id", "path", "blob_sha", "size_bytes"],
        "selected_tree_hashes": selected_tree_hashes,
    }


def build_upstream_analysis(project_root: str | Path, cache_root: str | Path | None = None) -> dict[str, Any]:
    """Build a deterministic report from public checkouts and safe metadata."""

    # Resolve to an absolute path: the node/python adapters are invoked with an
    # explicit ``cwd`` and receive the source path as an argument, so a relative
    # checkout path would be resolved twice and the adapter would silently fail
    # to execute (reporting zero checks). An absolute root keeps adapter
    # execution independent of the caller's working directory.
    root = Path(project_root).resolve()
    cache = Path(cache_root).resolve() if cache_root is not None else root / ".cache/upstreams"
    surfaces = load_yaml(root / "data/upstream_surface_manifest.yaml").get("surfaces", [])
    pins = {record["name"]: record for record in load_yaml(root / "data/upstream_manifest.yaml").get("upstreams", [])}
    names = ("blake", "quadmath", "symergetics", "quadcraft")
    checkouts = {name: cache / name for name in names}
    public = {
        name: {
            "available": checkout.exists(),
            "head": _git_head(checkout),
            "clean": _git_clean(checkout),
            "expected_commit": pins.get(name, {}).get("commit"),
            "pin_matches": (_git_head(checkout) == pins.get(name, {}).get("commit")) if checkout.exists() and pins.get(name, {}).get("commit") else None,
        }
        for name, checkout in checkouts.items()
    }
    surface_reports = {
        surface["upstream"]: _surface_report(
            checkouts.get(surface["upstream"], cache / surface["upstream"]),
            surface,
            pins.get(surface["upstream"], {}).get("commit"),
        )
        for surface in surfaces
        if surface["upstream"] in checkouts
    }
    quadmath_modules = {
        relative: _python_inventory(checkouts["quadmath"] / relative, symbols)
        for relative, symbols in {
            "src/quadray.py": ["Quadray", "integer_tetra_volume", "ace_tetravolume_5x5", "quadray_from_xyz"],
            "src/information.py": ["fisher_information_quadray", "active_inference_step"],
            "src/discrete_variational.py": [],
        }.items()
    }
    report: dict[str, Any] = {
        "schema_version": 2,
        "project": "blake_fourfold_synergetics",
        "public_checkouts": public,
        "blake": {**_blake_report(checkouts["blake"]), "surface": surface_reports.get("blake", {})},
        "quadmath": {"surface": surface_reports.get("quadmath", {}), "modules": quadmath_modules, "execution": _quadmath_execution(checkouts["quadmath"])},
        "symergetics": {"surface": surface_reports.get("symergetics", {}), "execution": _symergetics_execution(checkouts["symergetics"])},
        "quadcraft": {"surface": surface_reports.get("quadcraft", {}), "execution": _quadcraft_execution(checkouts["quadcraft"])},
        "fonds": _fonds_report(root),
        "fuller_private_metadata": _private_report(
            root,
            cache / "fuller_synergetics_corpus",
            pins.get("fuller_synergetics_corpus", {}).get("commit"),
        ),
    }
    blake = report["blake"]
    symergetics = report["symergetics"]["execution"]
    quadmath_symbols = sum(len(module.get("symbols", [])) for module in quadmath_modules.values())
    public_pin_mismatches = sum(record.get("pin_matches") is False for record in public.values())
    private = report["fuller_private_metadata"]
    pin_mismatches = public_pin_mismatches + int(private.get("pin_matches") is False)
    surface_checksums = sum(len(surface.get("checksums", {})) for surface in surface_reports.values())
    missing_symbols = sum(len(surface.get("missing_symbols", [])) for surface in surface_reports.values())
    symergetics_execution = report["symergetics"]["execution"]
    ratio = (
        "{}:{}:{}".format(
            symergetics_execution.get("tetrahedron_volume", 1),
            symergetics_execution.get("octahedron_volume", 4),
            symergetics_execution.get("cuboctahedron_volume", 20),
        )
        if symergetics_execution.get("executed")
        else "unavailable"
    )
    report["summary"] = {
        "upstream_surfaces": len(surfaces),
        "blake_targets": int(blake.get("target_count", 0)),
        "blake_categories": int(blake.get("category_count", 0)),
        "quadmath_api_surface": quadmath_symbols,
        "synergetics_volume_ratio": ratio,
        "quadcraft_checks": int(report["quadcraft"]["execution"].get("checks", 0)),
        "quadcraft_checks_passed": int(report["quadcraft"]["execution"].get("passed_checks", 0)),
        "local_fonds": int(report["fonds"]["available_count"]),
        "fuller_sections": int(report["fuller_private_metadata"]["section_count"]),
        "upstream_pin_mismatches": pin_mismatches,
        "unclean_public_checkouts": sum(record.get("clean") is False for record in public.values()),
        "selected_surface_mismatches": sum(
            not item.get("matches", False)
            for surface in surface_reports.values()
            for item in surface.get("selected_tree_hashes", {}).values()
        ),
        "selected_surface_missing": sum(
            len(surface.get("missing_paths", [])) for surface in surface_reports.values()
        ),
        "surface_checksums": surface_checksums,
        "missing_surface_symbols": missing_symbols,
        "private_metadata_matches": int(private.get("metadata_matches", 0)),
        "private_metadata_status": (
            "synthetic_fixture"
            if private["synthetic"]
            else "verified"
            if private.get("checkout_clean") is True
            and private.get("pin_matches") is True
            and private.get("metadata_checked") == private.get("metadata_matches") == private.get("section_count")
            else "not_checked_private_checkout_absent"
            if not private.get("checkout_available")
            else "mismatch"
        ),
    }
    return report


def write_upstream_analysis(project_root: str | Path, output_path: str | Path | None = None) -> Path:
    root = Path(project_root)
    output = Path(output_path) if output_path is not None else root / "output/data/upstream_analysis.json"
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(json.dumps(build_upstream_analysis(root), indent=2, sort_keys=True) + "\n", encoding="utf-8")
    return output


def _summary_counter(summary: dict[str, Any], field: str, errors: list[str]) -> int | None:
    """Read an integer summary counter, recording a diagnostic instead of raising."""

    value = summary.get(field)
    if isinstance(value, bool) or not isinstance(value, int):
        errors.append(f"upstream analysis summary field is not an integer: {field}")
        return None
    return value


def validate_upstream_analysis(path: str | Path) -> tuple[str, ...]:
    """Validate a generated analysis artifact without reacquiring sources."""

    try:
        document = json.loads(Path(path).read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as error:
        return (f"upstream analysis unreadable: {error}",)
    if not isinstance(document, dict):
        return ("upstream analysis must be a JSON mapping",)
    errors: list[str] = []
    if document.get("schema_version") != 2:
        errors.append("upstream analysis schema_version must be 2")
    summary = document.get("summary", {})
    if not isinstance(summary, dict):
        errors.append("upstream analysis summary must be a mapping")
        summary = {}
    public_checkouts = document.get("public_checkouts", {})
    if not isinstance(public_checkouts, dict):
        errors.append("upstream analysis public checkouts must be a mapping")
        public_checkouts = {}
    for name in ("blake", "quadmath", "symergetics", "quadcraft"):
        checkout = public_checkouts.get(name, {})
        if not isinstance(checkout, dict):
            errors.append(f"public upstream checkout entry is not a mapping: {name}")
            continue
        if checkout.get("available") is not True:
            errors.append(f"public upstream checkout unavailable: {name}")
        elif checkout.get("pin_matches") is not True:
            errors.append(f"public upstream checkout is not at its pinned revision: {name}")
        elif checkout.get("clean") is not True:
            errors.append(f"public upstream checkout is not clean: {name}")
    for name in ("blake", "quadmath", "symergetics", "quadcraft"):
        entry = document.get(name, {})
        surface = entry.get("surface", {}) if isinstance(entry, dict) else {}
        if not isinstance(surface, dict):
            surface = {}
        source_paths = surface.get("source_paths")
        if not isinstance(source_paths, list) or not source_paths:
            errors.append(f"{name} surface has no selected source paths")
        elif any(
            not isinstance(record, dict) or record.get("available") is not True
            for record in source_paths
        ):
            errors.append(f"{name} surface has unavailable source paths")
        hashes = surface.get("selected_tree_hashes")
        if not isinstance(hashes, dict):
            errors.append(f"{name} selected surface does not match its pinned tree")
        elif not hashes:
            errors.append(f"{name} surface has no selected tree hashes")
        elif any(
            not isinstance(item, dict) or item.get("matches") is not True
            for item in hashes.values()
        ):
            errors.append(f"{name} selected surface does not match its pinned tree")
    for name in ("quadmath", "symergetics", "quadcraft"):
        entry = document.get(name, {})
        execution = entry.get("execution", {}) if isinstance(entry, dict) else {}
        if not isinstance(execution, dict) or execution.get("executed") is not True:
            errors.append(f"{name} adapter did not execute")
    ratio = summary.get("synergetics_volume_ratio")
    if not isinstance(ratio, str) or not ratio.strip() or ratio == "unavailable":
        errors.append("analysis reports an unavailable synergetics volume ratio")
    for field in (
        "upstream_pin_mismatches",
        "unclean_public_checkouts",
        "selected_surface_mismatches",
        "selected_surface_missing",
        "missing_surface_symbols",
    ):
        count = _summary_counter(summary, field, errors)
        if count:
            errors.append(f"analysis reports {count} {field.replace('_', ' ')}")
    quadcraft_checks = _summary_counter(summary, "quadcraft_checks", errors)
    if quadcraft_checks is not None and quadcraft_checks <= 0:
        errors.append("analysis reports no executed quadcraft checks")
    if "quadcraft_checks_passed" in summary:
        quadcraft_passed = _summary_counter(summary, "quadcraft_checks_passed", errors)
        if quadcraft_passed is not None and quadcraft_passed <= 0:
            errors.append("analysis reports no passing quadcraft checks")
        elif (
            quadcraft_passed is not None
            and quadcraft_checks is not None
            and quadcraft_checks > 0
            and quadcraft_passed < quadcraft_checks
        ):
            errors.append(f"analysis reports {quadcraft_passed} of {quadcraft_checks} quadcraft checks passing")
    private = document.get("fuller_private_metadata", {})
    if not isinstance(private, dict) or private.get("private") is not True or private.get("release") != "metadata_only":
        errors.append("private Fuller analysis is not metadata-only")
    elif private.get("checkout_available") and private.get("checkout_clean") is not True:
        errors.append("private Fuller checkout is not clean")
    return tuple(errors)


def verify_private_fuller_sections(project_root: str | Path, checkout: str | Path) -> tuple[str, ...]:
    """Verify the private 14-section manifest without exporting private text."""

    root = Path(project_root)
    checkout = Path(checkout)
    manifest = load_yaml(private_section_manifest_path(root))
    errors: list[str] = []
    if manifest.get("private") is not True or manifest.get("release") != "metadata_only":
        errors.append("private Fuller manifest is not metadata-only")
    if not checkout.exists() or not (checkout / ".git").exists():
        return tuple(errors + ["private Fuller checkout is unavailable"])
    expected_commit = str(manifest.get("source_commit", ""))
    if _git_head(checkout) != expected_commit:
        errors.append("private Fuller checkout is not at the manifest commit")
    if _git_clean(checkout) is not True:
        errors.append("private Fuller checkout is not clean")
    for section in manifest.get("sections", []):
        relative = str(section.get("path", ""))
        path = checkout / relative
        if not path.is_file():
            errors.append(f"private Fuller section missing: {section.get('id')}")
            continue
        if path.stat().st_size != int(section.get("size_bytes", 0)):
            errors.append(f"private Fuller section byte mismatch: {section.get('id')}")
        if _git_blob_sha(checkout, relative) != section.get("blob_sha"):
            errors.append(f"private Fuller section blob mismatch: {section.get('id')}")
    return tuple(errors)
