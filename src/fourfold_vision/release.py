"""Fail-closed public-release selection and manifest generation."""

from __future__ import annotations

import fnmatch
import json
import re
import subprocess
import unicodedata
from html.parser import HTMLParser
from pathlib import Path
from tempfile import TemporaryDirectory
from typing import Any
from urllib.parse import unquote, urlsplit

from yaml import YAMLError

from .evidence import (
    SYNTHETIC_SECTION_MANIFEST,
    fuller_aggregate_caption,
    load_yaml,
    private_section_manifest_path,
    sha256_file,
    validate_private_section_manifest,
    validate_rights_gate,
)
from .figures import _rgb_sha256, generate_private_aggregate_figure

_AGGREGATE = "fig:fuller_section_aggregate"
_PLOT = "fuller_section_aggregate.png"
_PDFS = {
    "output/pdf/blake_fourfold_synergetics_combined.pdf",
    "output/slides/04_evidence_and_provenance_slides.pdf",
}
_PREVIEW_HTML = {
    "output/web/index.html",
    "output/web/manuscript__04_evidence_and_provenance.html",
}


def _matches(path: str, patterns: list[str]) -> bool:
    return any(fnmatch.fnmatch(path, pattern) for pattern in patterns)


def _tracked_files(root: Path) -> set[str] | None:
    marker = root / ".git"
    if not marker.exists() and not marker.is_symlink():
        return None
    if marker.is_symlink():
        raise ValueError("unexpected Git marker symlink")
    listing = subprocess.run(
        ["git", "-C", str(root), "ls-files", "-z"], capture_output=True, check=True, timeout=30,
    )
    return {path.decode("utf-8") for path in listing.stdout.split(b"\0") if path}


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


def _words(text: str) -> str:
    # PDF extraction can split words at line breaks and preserve font ligatures.
    return re.sub("[^a-z0-9]", "", unicodedata.normalize("NFKC", text).casefold())


class _PreviewHTML(HTMLParser):
    def __init__(self) -> None:
        super().__init__()
        self.images: list[tuple[str, str]] = []
        self.text: list[str] = []
        self.figures: list[tuple[list[tuple[str, str]], list[str]]] = []
        self.in_figure = False
        self.in_caption = False

    def handle_data(self, data: str) -> None:
        self.text.append(data)
        if self.in_caption and self.in_figure:
            self.figures[-1][1].append(data)

    def handle_endtag(self, tag: str) -> None:
        if tag == "figure":
            self.in_figure = False
            self.in_caption = False
        if tag == "figcaption":
            self.in_caption = False

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        if tag == "figure":
            self.figures.append(([], []))
            self.in_figure = True
        if tag == "figcaption" and self.in_figure:
            self.in_caption = True
        if tag == "img":
            fields = dict(attrs)
            self.images.append((fields.get("src") or "", fields.get("alt") or ""))
            if self.in_figure:
                self.figures[-1][0].append(self.images[-1])


def _fixture_metadata(root: Path, registry: dict[str, Any]) -> dict[str, Any]:
    """Require an explicit, current synthetic source before trusting a plot."""
    record = registry.get(_AGGREGATE)
    metadata = record.get("metadata") if isinstance(record, dict) else None
    fixture = root / SYNTHETIC_SECTION_MANIFEST
    if (
        not isinstance(metadata, dict)
        or record.get("filename") != _PLOT
        or record.get("caption") != fuller_aggregate_caption(True)
        or metadata.get("alt_text") != fuller_aggregate_caption(True)
        or metadata.get("accessibility_note") != fuller_aggregate_caption(True)
        or metadata.get("synthetic") is not True
        or metadata.get("source_scope") != "synthetic_fixture"
        or metadata.get("rights_status") != "synthetic_preview_only"
        or private_section_manifest_path(root) != fixture
        or fixture.is_symlink()
        or metadata.get("manifest_sha256") != sha256_file(fixture)
        or load_yaml(fixture).get("synthetic") is not True
        or validate_private_section_manifest(fixture)
        or not re.fullmatch("[0-9a-f]{64}", str(metadata.get("artifact_rgb_sha256")))
        or not re.fullmatch("[0-9a-f]{64}", str(metadata.get("artifact_sha256")))
    ):
        raise ValueError("unverified synthetic section figure")
    plot = root / "output/figures" / _PLOT
    if plot.is_symlink() or (
        plot.exists() and (
            sha256_file(plot) != metadata["artifact_sha256"]
            or _rgb_sha256(plot) != metadata["artifact_rgb_sha256"]
        )
    ):
        raise ValueError("section figure differs from the synthetic registry")
    # The registry writer can also run on an existing directory. Recreate just
    # this plot from the explicitly selected stand-in before accepting its hash.
    with TemporaryDirectory(prefix="fourfold-fixture-") as folder:
        reference = generate_private_aggregate_figure(Path(folder), fixture)
        if _rgb_sha256(reference) != metadata["artifact_rgb_sha256"]:
            raise ValueError("section figure was not generated from the fixture")
    return metadata


def _image_count(pdf: Path, page: int) -> int:
    """Count actual images separately from PDF transparency masks."""
    result = subprocess.run(
        ["pdfimages", "-f", str(page), "-l", str(page), "-list", str(pdf.resolve())],
        check=True, timeout=30, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL,
    )
    rows = [line.split() for line in result.stdout.splitlines()[2:] if line.strip()]
    if any(len(row) < 3 or row[0] != str(page).encode() for row in rows):
        raise ValueError("invalid page inventory")
    return sum(row[2] == b"image" for row in rows)


def _page_has_plot(pdf: Path, page: int, digest: str) -> bool:
    """Match the only image on the verified figure page to the fixture."""
    if _image_count(pdf, page) != 1:
        return False
    with TemporaryDirectory(prefix="fourfold-plot-") as folder:
        prefix = Path(folder) / "image"
        subprocess.run(
            ["pdfimages", "-f", str(page), "-l", str(page), "-png", str(pdf.resolve()), str(prefix)],
            check=True, timeout=30, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
        )
        for image in Path(folder).glob("image-*.png"):
            try:
                if _rgb_sha256(image) == digest:
                    return True
            except ValueError:
                # Soft masks are separate grayscale images in a PDF.
                continue
    return False


def _audit_render(root: Path, path: Path, metadata: dict[str, Any], excluded: bool) -> str | None:
    """Inspect selected documents and the separate local HTML preview."""
    relative = path.relative_to(root).as_posix()
    caption = _words(fuller_aggregate_caption(True))
    html = None
    if path.suffix.lower() == ".pdf":
        result = subprocess.run(
            ["pdftotext", "-enc", "UTF-8", str(path.resolve()), "-"],
            stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, check=True, timeout=30,
        )
        pages = [_words(page) for page in result.stdout.decode("utf-8").split("\f")]
    else:
        html = _PreviewHTML()
        html.feed(path.read_text(encoding="utf-8"))
        html.close()
        pages = [_words(" ".join(html.text))]
    text = "".join(pages)
    if any(
        marker in text
        for marker in (
            "privatefullersection",
            "localmetadataonlyfullermanifest",
            "privatemetadatabuild",
        )
    ):
        return "private section material in render"

    if html is None:
        if relative in _PDFS or caption in text:
            matches = [n for n, page in enumerate(pages, 1) if caption in page]
            if not metadata or len(matches) != 1:
                return "missing or ambiguous synthetic figure caption"
            page = matches[0]
            # The pinned Beamer renderer separates an image frame from its
            # caption frame. Accept only the same heading, the adjacent pair
            # and the entire numbered caption, with no image on the latter.
            if relative == "output/slides/04_evidence_and_provenance_slides.pdf" and page > 1:
                heading = pages[page - 2]
                if heading and re.fullmatch(re.escape(heading) + r"figure[0-9]+" + caption, pages[page - 1]):
                    if _image_count(path, page):
                        return "unexpected image on the separate caption frame"
                    page -= 1
            if not _page_has_plot(path, page, metadata["artifact_rgb_sha256"]):
                return "embedded figure does not match the synthetic plot"
    else:
        plots = [
            (src, alt) for src, alt in html.images
            if Path(unquote(urlsplit(src).path)).name == _PLOT
        ]
        if relative in _PREVIEW_HTML or plots or caption in text:
            if not excluded:
                return "exported HTML depends on the excluded section figure"
            labeled = [images for images, words in html.figures if caption in _words(" ".join(words))]
            if not metadata or len(plots) != 1 or labeled != [plots]:
                return "missing synthetic figure or caption in preview"
            src, alt = plots[0]
            url = urlsplit(src)
            expected = root / "output/figures" / _PLOT
            if (
                url.scheme
                or url.netloc
                or Path(unquote(url.path)).is_absolute()
                or caption not in _words(alt)
                or not expected.is_file()
                or (path.parent / unquote(url.path)).resolve() != expected.resolve()
            ):
                return "preview does not reference the verified local synthetic plot"
    return None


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
    try:
        candidates, tracked = _candidate_files(root)
    except (OSError, ValueError, subprocess.SubprocessError):
        return ("cannot verify public release paths and Git index",)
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
            if tracked is not None and relative in tracked and relative.startswith("output/"):
                errors.append(f"excluded generated preview must be untracked: {relative}")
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
    metadata: dict[str, Any] = {}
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
                if _AGGREGATE in registry:
                    try:
                        metadata = _fixture_metadata(root, registry)
                    except (OSError, ValueError, KeyError, TypeError, YAMLError):
                        errors.append("public release requires a verified synthetic section figure")
                public_pngs = {
                    str(record.get("filename"))
                    for record in registry.values()
                    if isinstance(record, dict)
                }
                public_pngs.add("fourfold_vision_cover.png")
                for path in allowed:
                    if path.suffix.lower() == ".png" and path.parent.name == "figures" and path.name not in public_pngs:
                        errors.append(f"public release figure has no registry membership: {path.name}")
    # Inspect preview-only HTML too. Its PNG is deliberately absent from exports.
    previews = [root / name for name in sorted(_PREVIEW_HTML) if name in excluded]
    for path in [*allowed, *previews]:
        relative = path.relative_to(root).as_posix()
        if path.is_symlink():
            continue
        if relative == f"output/figures/{_PLOT}":
            errors.append("the standalone section figure must be excluded")
        if path.suffix.lower() not in {".pdf", ".html", ".htm"}:
            continue
        try:
            problem = _audit_render(root, path, metadata, relative in excluded)
        except (OSError, ValueError, subprocess.SubprocessError):
            problem = "cannot inspect render (PDF inspection requires Poppler)"
        if problem:
            errors.append(f"{relative}: {problem}")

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
