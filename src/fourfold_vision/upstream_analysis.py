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

from .evidence import load_yaml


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


def _git_blob_sha(checkout: Path, relative_path: str) -> str | None:
    result = subprocess.run(
        ["git", "-C", str(checkout), "hash-object", relative_path],
        capture_output=True,
        text=True,
        check=False,
    )
    return result.stdout.strip() if result.returncode == 0 else None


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


def _surface_report(checkout: Path, surface: dict[str, Any]) -> dict[str, Any]:
    paths = []
    checksums: dict[str, str] = {}
    for relative in surface.get("source_paths", []):
        path = checkout / relative
        record = {"path": relative, "available": path.exists()}
        if path.exists() and path.is_file():
            record["bytes"] = path.stat().st_size
            record["sha256"] = _sha256(path)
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


def _private_report(root: Path, checkout: Path, expected_commit: str | None) -> dict[str, Any]:
    document = load_yaml(root / "data/fuller_section_manifest.yaml")
    sections = document.get("sections", [])
    sizes = [int(section.get("size_bytes", 0)) for section in sections]
    checkout_available = checkout.exists() and (checkout / ".git").exists()
    hash_matches = 0
    metadata_checked = 0
    if checkout_available:
        for section in sections:
            relative = str(section.get("path", ""))
            file_path = checkout / relative
            if not file_path.is_file():
                continue
            metadata_checked += 1
            if file_path.stat().st_size == int(section.get("size_bytes", 0)) and _git_blob_sha(checkout, relative) == section.get("blob_sha"):
                hash_matches += 1
    return {
        "private": bool(document.get("private")),
        "release": document.get("release"),
        "source_commit": document.get("source_commit"),
        "checkout_available": checkout_available,
        "checkout_head": _git_head(checkout),
        "expected_commit": expected_commit,
        "pin_matches": (_git_head(checkout) == expected_commit) if checkout_available and expected_commit else None,
        "metadata_checked": metadata_checked,
        "metadata_matches": hash_matches,
        "section_count": len(sections),
        "total_size_bytes": sum(sizes),
        "max_size_bytes": max(sizes, default=0),
        "section_ids": [section.get("id") for section in sections],
        "metadata_fields": ["id", "path", "blob_sha", "size_bytes"],
    }


def build_upstream_analysis(project_root: str | Path, cache_root: str | Path | None = None) -> dict[str, Any]:
    """Build a deterministic report from public checkouts and safe metadata."""

    root = Path(project_root)
    cache = Path(cache_root) if cache_root is not None else root / ".cache/upstreams"
    surfaces = load_yaml(root / "data/upstream_surface_manifest.yaml").get("surfaces", [])
    pins = {record["name"]: record for record in load_yaml(root / "data/upstream_manifest.yaml").get("upstreams", [])}
    names = ("blake", "quadmath", "symergetics", "quadcraft")
    checkouts = {name: cache / name for name in names}
    public = {
        name: {
            "available": checkout.exists(),
            "head": _git_head(checkout),
            "expected_commit": pins.get(name, {}).get("commit"),
            "pin_matches": (_git_head(checkout) == pins.get(name, {}).get("commit")) if checkout.exists() and pins.get(name, {}).get("commit") else None,
        }
        for name, checkout in checkouts.items()
    }
    surface_reports = {
        surface["upstream"]: _surface_report(checkouts.get(surface["upstream"], cache / surface["upstream"]), surface)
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
        "schema_version": 1,
        "project": "blake_fourfold_synergetics",
        "public_checkouts": public,
        "blake": _blake_report(checkouts["blake"]),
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
        "surface_checksums": surface_checksums,
        "missing_surface_symbols": missing_symbols,
        "private_metadata_matches": int(private.get("metadata_matches", 0)),
        "private_metadata_status": (
            "verified"
            if private.get("checkout_available") and private.get("metadata_checked") == private.get("metadata_matches") == private.get("section_count")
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


def validate_upstream_analysis(path: str | Path) -> tuple[str, ...]:
    """Validate a generated analysis artifact without reacquiring sources."""

    document = json.loads(Path(path).read_text(encoding="utf-8"))
    summary = document.get("summary", {})
    errors: list[str] = []
    public_checkouts = document.get("public_checkouts", {})
    for name in ("blake", "quadmath", "symergetics", "quadcraft"):
        checkout = public_checkouts.get(name, {})
        if checkout.get("available") is not True:
            errors.append(f"public upstream checkout unavailable: {name}")
        elif checkout.get("pin_matches") is not True:
            errors.append(f"public upstream checkout is not at its pinned revision: {name}")
    for field in ("upstream_pin_mismatches", "missing_surface_symbols"):
        if int(summary.get(field, 0)):
            errors.append(f"analysis reports {summary[field]} {field.replace('_', ' ')}")
    for name in ("quadmath", "symergetics", "quadcraft"):
        execution = document.get(name, {}).get("execution", {})
        if execution.get("available") and not execution.get("executed"):
            errors.append(f"{name} checkout was available but its adapter did not execute")
    private = document.get("fuller_private_metadata", {})
    if private.get("private") is not True or private.get("release") != "metadata_only":
        errors.append("private Fuller analysis is not metadata-only")
    return tuple(errors)
