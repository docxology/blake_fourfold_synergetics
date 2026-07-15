import re
import subprocess
import sys
from pathlib import Path

from fourfold_vision.manuscript_variables import generate_variables, manuscript_tokens, save_variables, unresolved_tokens


ROOT = Path(__file__).resolve().parents[1]


def test_all_manuscript_tokens_are_generated() -> None:
    variables = generate_variables(ROOT)
    source = "\n".join(path.read_text(encoding="utf-8") for path in (ROOT / "manuscript").glob("*.md"))
    tokens = set(re.findall(r"\{\{([A-Z0-9_]+)\}\}", source))
    assert tokens <= set(variables)
    assert variables["GEOMETRY_INVARIANTS"] == "passed"
    assert variables["WARRANT_CLASS_COUNT"] == "5"
    assert variables["GRAPH_OUTPUT_COUNT"] == "2"
    assert variables["VALID_FRAME_CARDINALITIES"] == "1, 2, or 3"


def test_abstract_is_one_citation_free_source_attributed_paragraph() -> None:
    abstract_path = ROOT / "output/manuscript/00_abstract.md"
    abstract = (abstract_path if abstract_path.exists() else ROOT / "manuscript/00_abstract.md").read_text(encoding="utf-8")
    body = abstract.split("\n", 1)[1].strip()
    paragraphs = [paragraph.strip() for paragraph in re.split(r"\n\s*\n", body) if paragraph.strip()]
    assert len(paragraphs) == 1
    assert "[@" not in body
    assert "{{" not in body
    assert "Synergetics University" in body
    assert "there exists a line of reasoning that presents Fuller’s synergetic vision as a philosophical system" in body


def test_runtime_counts_are_not_frozen_in_the_manuscript_source() -> None:
    source = "\n".join(
        path.read_text(encoding="utf-8")
        for path in (ROOT / "manuscript").glob("*.md")
        if path.name not in {"AGENTS.md", "README.md", "SYNTAX.md"}
    )
    assert "Four statement types are kept separate" not in source
    assert "The graph has two outputs" not in source
    assert "samples 720" not in source
    assert "eight-check geometric identity" not in source


def test_token_map_is_string_valued_and_round_trips(tmp_path: Path) -> None:
    variables = generate_variables(ROOT)
    output = save_variables(variables, tmp_path / "manuscript_variables.json")
    assert output.exists()
    assert all(isinstance(value, str) for value in variables.values())
    assert manuscript_tokens(ROOT) <= set(variables)
    assert unresolved_tokens(tmp_path) == set()


def test_token_hydration_script_writes_resolved_tree() -> None:
    result = subprocess.run(
        [sys.executable, str(ROOT / "scripts/z_generate_manuscript_variables.py")],
        cwd=ROOT,
        capture_output=True,
        text=True,
        check=False,
    )
    assert result.returncode == 0, result.stderr + result.stdout
    assert unresolved_tokens(ROOT / "output/manuscript") == set()


def test_all_citation_keys_used_by_manuscript_exist_in_bib() -> None:
    source = "\n".join(path.read_text(encoding="utf-8") for path in (ROOT / "manuscript").glob("0*.md"))
    used = set(re.findall(r"@([a-z][a-z0-9_]+)", source))
    used -= {"fig", "sec", "eq", "tbl"}
    bib = (ROOT / "manuscript/references.bib").read_text(encoding="utf-8")
    defined = set(re.findall(r"@(?:article|book|incollection|misc)\{([a-z][a-z0-9_]+)", bib))
    assert used <= defined
