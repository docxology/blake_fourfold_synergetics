"""Small console entry points; domain logic remains in package modules."""

from __future__ import annotations

from pathlib import Path

from .evidence import (
    load_yaml,
    private_section_manifest_path,
    validate_bibliography,
    validate_citation_ledger,
    validate_claim_ledger,
    validate_cover_manifest,
    validate_fuller_conjecture_metadata,
    validate_anchor_baseline,
    validate_fonds_manifest,
    validate_private_section_manifest,
    validate_publication_config,
    validate_rights_gate,
    validate_source_ledger,
    validate_synergetics_university_ledger,
    validate_locator_ledger,
    validate_surface_manifest,
    validate_title_map,
    validate_upstream_metadata_audit,
    validate_upstream_manifest,
    write_provenance_manifest,
)
from .figures import generate_all_figures
from .figures import validate_figure_registry
from .geometry import verify_geometry_invariants
from .argument_graph import load_argument_graph, validate_argument_graph
from .statistics import validate_visibility_statistics, write_visibility_statistics
from .viewer import build_viewer
from .upstream_analysis import validate_upstream_analysis


def _root() -> Path:
    for start in (Path.cwd(), Path(__file__).resolve().parent):
        for candidate in (start, *start.parents):
            if (candidate / "data/argument_graph.yaml").is_file() and (
                candidate / "data/citation_ledger.yaml"
            ).is_file():
                return candidate
    raise SystemExit("Run this command from a prepared Fourfold project checkout.")


def build_figures_command() -> None:
    root = _root()
    paths = generate_all_figures(root / "output/figures", root / "data/argument_graph.yaml")
    write_visibility_statistics(root / "output/data/visibility_statistics.json")
    build_viewer(root / "output/web/fourfold_viewer.html")
    print(f"generated {len(paths)} figures and the browser viewer")


def validate_command() -> None:
    root = _root()
    manuscript = root / "docs/manuscript"
    citation_keys = {record["key"] for record in load_yaml(root / "data/citation_ledger.yaml").get("citations", [])}
    errors = list(validate_citation_ledger(root / "data/citation_ledger.yaml"))
    errors.extend(validate_upstream_manifest(root / "data/upstream_manifest.yaml"))
    errors.extend(
        validate_upstream_metadata_audit(
            root / "data/upstream_metadata_audit.yaml",
            root / "data/upstream_manifest.yaml",
            root / "data/citation_ledger.yaml",
        )
    )
    errors.extend(validate_rights_gate(root / "data/rights_matrix.yaml", public_release=False))
    errors.extend(validate_source_ledger(root / "data/source_ledger.yaml", citation_keys))
    errors.extend(validate_fonds_manifest(root / "data/fonds_manifest.yaml", citation_keys))
    errors.extend(validate_surface_manifest(root / "data/upstream_surface_manifest.yaml", citation_keys))
    errors.extend(validate_private_section_manifest(private_section_manifest_path(root)))
    errors.extend(validate_cover_manifest(root / "data/cover_manifest.yaml"))
    errors.extend(validate_publication_config(manuscript / "config.yaml"))
    claim_ids = {record["id"] for record in load_yaml(root / "data/claim_ledger.yaml").get("claims", [])}
    syu = load_yaml(root / "data/synergetics_university_ledger.yaml")
    section_ids = {
        section
        for record in syu.get("records", [])
        for section in record.get("manuscript_sections", [])
    }
    section_ids.update(path.stem for path in (manuscript).glob("*.md"))
    section_ids.update(
        line.split("{#", 1)[1].split("}", 1)[0]
        for path in (manuscript).glob("*.md")
        for line in path.read_text(encoding="utf-8").splitlines()
        if line.startswith("#") and "{#" in line
    )
    section_ids.update(section.removeprefix("sec:") for section in tuple(section_ids) if section.startswith("sec:"))
    errors.extend(validate_synergetics_university_ledger(root / "data/synergetics_university_ledger.yaml", citation_keys, claim_ids, section_ids))
    errors.extend(
        validate_fuller_conjecture_metadata(
            root / "data/citation_ledger.yaml",
            root / "data/synergetics_university_ledger.yaml",
            manuscript / "references.bib",
        )
    )
    errors.extend(validate_locator_ledger(root / "data/locator_ledger.yaml", citation_keys, claim_ids, section_ids))
    errors.extend(validate_anchor_baseline(root / "data/anchor_baseline.yaml", manuscript))
    errors.extend(validate_title_map(root / "data/title_map.yaml", manuscript))
    errors.extend(validate_claim_ledger(root / "data/claim_ledger.yaml", citation_keys))
    errors.extend(validate_bibliography(root / "data/citation_ledger.yaml", manuscript / "references.bib", manuscript))
    errors.extend(validate_argument_graph(load_argument_graph(root / "data/argument_graph.yaml"), citation_keys))
    errors.extend(validate_figure_registry(
        root / "output/figures/figure_registry.json",
        root / "output/figures",
        manuscript,
        project_root=root,
        claim_ids=claim_ids,
    ))
    statistics_path = root / "output/data/visibility_statistics.json"
    if statistics_path.exists():
        errors.extend(validate_visibility_statistics(statistics_path))
    else:
        errors.append("visibility statistics artifact is missing")
    report = verify_geometry_invariants()
    if not report.passed:
        errors.extend(report.errors)
    analysis_path = root / "output/data/upstream_analysis.json"
    if analysis_path.exists():
        errors.extend(validate_upstream_analysis(analysis_path))
    write_provenance_manifest(
        root / "data/upstream_manifest.yaml",
        root / "data/citation_ledger.yaml",
        root / "output/data/provenance_manifest.json",
        project_root=root,
    )
    if errors:
        raise SystemExit("\n".join(errors))
    print("project validation passed")
