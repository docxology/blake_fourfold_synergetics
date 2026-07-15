from pathlib import Path

from fourfold_vision.cli import build_figures_command, validate_command


def test_cli_commands_build_project_outputs(capsys) -> None:
    build_figures_command()
    validate_command()
    captured = capsys.readouterr().out
    assert "generated 14 figures" in captured
    assert "project validation passed" in captured
    root = Path(__file__).resolve().parents[1]
    assert (root / "output/data/provenance_manifest.json").exists()
    assert (root / "output/web/fourfold_viewer.html").exists()
    assert (root / "output/data/visibility_statistics.json").exists()
