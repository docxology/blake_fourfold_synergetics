from pathlib import Path
import shutil

from fourfold_vision.cli import build_figures_command, validate_command


ROOT = Path(__file__).resolve().parents[1]


def _stage_project(tmp_path: Path) -> Path:
    project = tmp_path / "project"
    shutil.copytree(ROOT / "data", project / "data")
    shutil.copytree(ROOT / "docs/manuscript", project / "docs/manuscript")
    shutil.copytree(ROOT / "assets", project / "assets")
    return project


def test_cli_commands_build_project_outputs(tmp_path, monkeypatch, capsys) -> None:
    project = _stage_project(tmp_path)
    monkeypatch.chdir(project)
    build_figures_command()
    validate_command()
    captured = capsys.readouterr().out
    assert "generated 14 figures" in captured
    assert "project validation passed" in captured
    assert (project / "output/data/provenance_manifest.json").exists()
    assert (project / "output/web/fourfold_viewer.html").exists()
    assert (project / "output/data/visibility_statistics.json").exists()
