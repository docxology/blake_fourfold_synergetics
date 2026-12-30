"""Real synthetic plots, PDF streams and HTML previews at the release boundary."""

import json
import shutil
import subprocess
from pathlib import Path
from textwrap import fill

import matplotlib.pyplot as plt
import pytest

from fourfold_vision.evidence import (
    PRIVATE_SECTION_MANIFEST,
    SYNTHETIC_SECTION_MANIFEST,
    fuller_aggregate_caption,
)
from fourfold_vision.figures import generate_private_aggregate_figure, write_figure_registry
from fourfold_vision.release import validate_public_release


ROOT = Path(__file__).resolve().parents[1]
PLOT = "output/figures/fuller_section_aggregate.png"
REGISTRY = "output/figures/figure_registry.json"
COMBINED = "output/pdf/blake_fourfold_synergetics_combined.pdf"
SLIDES = "output/slides/04_evidence_and_provenance_slides.pdf"


@pytest.fixture
def preview(tmp_path: Path) -> Path:
    (tmp_path / "data").mkdir()
    for name in (SYNTHETIC_SECTION_MANIFEST, "data/public_release_allowlist.yaml", "data/rights_matrix.yaml"):
        shutil.copyfile(ROOT / name, tmp_path / name)
    figures = tmp_path / "output/figures"
    manifest = tmp_path / SYNTHETIC_SECTION_MANIFEST
    generate_private_aggregate_figure(figures, manifest)
    write_figure_registry(figures, manifest)
    return tmp_path


def _plot_pdf(path: Path, plot: Path, caption: str) -> None:
    """Embed the image at native resolution and keep its caption as PDF text."""
    path.parent.mkdir(parents=True, exist_ok=True)
    pixels = plt.imread(plot)
    height, width = pixels.shape[:2]
    # One PDF point per pixel avoids resampling at a fractional scale.
    dpi = 72
    figure = plt.figure(figsize=(width / dpi + 1, height / dpi + 1.5), dpi=dpi)
    try:
        figure.figimage((pixels * 255).round().astype("uint8"), origin="upper")
        figure.text(0.02, 0.97, fill(caption, 80), va="top", fontsize=9)
        figure.savefig(path, format="pdf", dpi=dpi)
    finally:
        plt.close(figure)


def test_pdf_requires_both_synthetic_caption_and_matching_image(preview: Path) -> None:
    caption = fuller_aggregate_caption(True)
    _plot_pdf(preview / COMBINED, preview / PLOT, caption)
    assert validate_public_release(preview, write_manifest=False) == ()

    # A different real, project-owned image cannot be passed off under the same label.
    _plot_pdf(preview / SLIDES, ROOT / "output/figures/blake_evidence_matrix.png", caption)
    errors = validate_public_release(preview, write_manifest=False)
    assert any(SLIDES in error and "embedded figure" in error for error in errors)

    _plot_pdf(preview / SLIDES, preview / PLOT, "Outdated caption")
    errors = validate_public_release(preview, write_manifest=False)
    assert any(SLIDES in error and "caption" in error for error in errors)

    _plot_pdf(preview / SLIDES, preview / PLOT, caption)
    (preview / PLOT).unlink()
    # A checkout keeps the registry but deliberately omits the standalone PNG.
    assert validate_public_release(preview, write_manifest=False) == ()


def test_release_rejects_unreadable_pdf_and_renamed_private_render(tmp_path: Path) -> None:
    (tmp_path / "data").mkdir()
    policy = "data/public_release_allowlist.yaml"
    shutil.copyfile(ROOT / policy, tmp_path / policy)
    output = tmp_path / "output/web"
    output.mkdir(parents=True)
    (output / "bad.pdf").write_bytes(b"invalid PDF")
    (output / "old.html").write_text(
        f"<p>{fuller_aggregate_caption(False)}</p>", encoding="utf-8"
    )
    errors = validate_public_release(tmp_path, write_manifest=False)
    assert any("bad.pdf" in error and "cannot inspect" in error for error in errors)
    assert any("old.html" in error and "private section" in error for error in errors)


def test_html_preview_must_resolve_the_verified_plot_and_stay_out_of_export(preview: Path) -> None:
    path = preview / "output/web/index.html"
    path.parent.mkdir()
    caption = fuller_aggregate_caption(True)
    html = (
        f'<figure><img src="../figures/fuller_section_aggregate.png" alt="{caption}">'
        f"<figcaption>{caption}</figcaption></figure>"
    )
    path.write_text(html, encoding="utf-8")
    assert validate_public_release(preview) == ()
    report = json.loads((preview / "output/reports/public_release_manifest.json").read_bytes())
    assert {PLOT, "output/web/index.html"} <= set(report["excluded_files"])

    copy = path.with_name("unlisted-copy.html")
    copy.write_text(html, encoding="utf-8")
    errors = validate_public_release(preview, write_manifest=False)
    assert any("exported HTML" in error for error in errors)
    copy.unlink()
    path.write_text(html.replace("<figcaption>", "</figure><figure><figcaption>"), encoding="utf-8")
    assert any("caption in preview" in msg for msg in validate_public_release(preview, write_manifest=False))
    path.write_text(html.replace("figcaption", "span"), encoding="utf-8")
    errors = validate_public_release(preview, write_manifest=False)
    assert any("caption in preview" in error for error in errors)
    path.write_text(html.replace("../figures/", "https://example.invalid/"), encoding="utf-8")
    assert any("verified local" in error for error in validate_public_release(preview, write_manifest=False))
    path.write_text(html, encoding="utf-8")
    (preview / PLOT).unlink()
    assert any("verified local" in error for error in validate_public_release(preview, write_manifest=False))


@pytest.mark.parametrize("change", ["active", "fixture", "registry", "plot", "relabeled"])
def test_release_rejects_changed_figure_provenance(preview: Path, change: str) -> None:
    if change == "active":
        # Select an alternate input with invented data only.
        shutil.copyfile(preview / SYNTHETIC_SECTION_MANIFEST, preview / PRIVATE_SECTION_MANIFEST)
    elif change == "fixture":
        with (preview / SYNTHETIC_SECTION_MANIFEST).open("a", encoding="utf-8") as stream:
            stream.write("\n# changed source\n")
    elif change == "relabeled":
        shutil.copyfile(ROOT / "output/figures/blake_evidence_matrix.png", preview / PLOT)
        write_figure_registry(preview / "output/figures", preview / SYNTHETIC_SECTION_MANIFEST)
    elif change == "registry":
        registry = json.loads((preview / REGISTRY).read_bytes())
        registry["fig:fuller_section_aggregate"]["metadata"]["synthetic"] = False
        (preview / REGISTRY).write_text(json.dumps(registry), encoding="utf-8")
    else:
        (preview / PLOT).write_bytes(b"changed plot")
    errors = validate_public_release(preview, write_manifest=False)
    assert any("verified synthetic section figure" in error for error in errors)


def test_only_adjacent_matching_fixture_frames_are_accepted(preview: Path) -> None:
    """Match the pinned renderer's split slide layout without accepting decoys."""
    from matplotlib.backends.backend_pdf import PdfPages

    out = preview / SLIDES
    out.parent.mkdir(parents=True)
    pixels = (plt.imread(preview / PLOT) * 255).round().astype("uint8")
    caption = "Figure 14: " + fuller_aggregate_caption(True)
    height, width = pixels.shape[:2]

    def write(header: str, *, decoy: bool = False) -> None:
        with PdfPages(out) as pdf:
            for i in range(2):
                fig = plt.figure(figsize=(width / 72 + 2, height / 72 + 2), dpi=72)
                try:
                    fig.text(0.02, 0.97, header if i else "Evidence")
                    if i:
                        fig.text(0.02, 0.90, fill(caption, 80))
                    else:
                        fig.figimage(pixels, origin="upper")
                        if decoy:
                            fig.figimage(pixels[:40, :40], xo=width + 10, origin="upper")
                    pdf.savefig(fig, dpi=72)
                finally:
                    plt.close(fig)

    write("Evidence")
    assert validate_public_release(preview, write_manifest=False) == ()
    write("Different heading")
    assert any("embedded figure" in e for e in validate_public_release(preview, write_manifest=False))
    with plt.rc_context({"image.composite_image": False}):
        write("Evidence", decoy=True)
    assert any("embedded figure" in e for e in validate_public_release(preview, write_manifest=False))


def test_excluded_preview_must_stay_out_of_the_git_index(preview: Path) -> None:
    subprocess.run(["git", "init", "-q"], cwd=preview, check=True)
    path = "output/web/index.html"
    html = preview / path
    html.parent.mkdir()
    caption = fuller_aggregate_caption(True)
    html.write_text(
        f'<figure><img src="../figures/fuller_section_aggregate.png" alt="{caption}">'
        f"<figcaption>{caption}</figcaption></figure>",
        encoding="utf-8",
    )
    assert validate_public_release(preview, write_manifest=False) == ()
    subprocess.run(["git", "add", "--", path], cwd=preview, check=True)
    errors = validate_public_release(preview, write_manifest=False)
    assert f"excluded generated preview must be untracked: {path}" in errors


def test_unreadable_index_does_not_fall_back_to_an_untracked_export(preview: Path) -> None:
    subprocess.run(["git", "init", "-q"], cwd=preview, check=True)
    (preview / ".git/index").write_bytes(b"broken index")
    assert validate_public_release(preview) == ("cannot verify public release paths and Git index",)
    assert not (preview / "output/reports/public_release_manifest.json").exists()
