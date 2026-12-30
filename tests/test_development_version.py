"""Keep the development environment and archived paper independently reproducible."""

from datetime import date
import json
from pathlib import Path
import tomllib

import yaml

from fourfold_vision import __version__


ROOT = Path(__file__).resolve().parents[1]


def test_development_identity_and_archived_paper() -> None:
    version = tomllib.loads((ROOT / "pyproject.toml").read_text())["project"]["version"]
    components = version.split(".")
    assert len(components) == 3 or (len(components) == 4 and components[3].isdigit())
    date.fromisoformat("-".join(components[:3]))
    lock = tomllib.loads((ROOT / "uv.lock").read_text())
    package, = (p for p in lock["package"] if p["name"] == "blake-fourfold-synergetics")
    citation = yaml.safe_load((ROOT / "CITATION.cff").read_text())
    archive = yaml.safe_load((ROOT / "docs/releases/v0.3.0/CITATION.cff").read_text())
    paper = yaml.safe_load((ROOT / "docs/manuscript/config.yaml").read_text())
    current = json.loads((ROOT / ".zenodo.json").read_text())
    edition = ROOT / "docs/releases/v0.3.0"
    deposit = json.loads((edition / "zenodo.json").read_text())
    archived = yaml.safe_load((edition / "manuscript-config.yaml").read_text())
    software = json.loads((ROOT / "codemeta.json").read_text())
    assert version == __version__ == citation["version"] == software["version"]
    assert version == paper["paper"]["version"] == current["version"]
    assert current["license"] == software["license"].split("/")[-1]
    assert {"publication_date", "doi"}.isdisjoint(current)
    assert "date" not in paper["paper"]
    assert paper["publication"]["release_status"] == "unreleased"
    assert paper["publication"]["last_published_version"] == "0.3.0"
    assert paper["publication"]["doi_status"] == "forthcoming"
    assert not paper["publication"]["doi"]
    assert "suggested_citation" not in paper["publication"]
    assert package["version"] == ".".join(str(int(piece)) for piece in version.split("."))
    assert "dateCreated" not in software and "datePublished" not in software
    assert software["license"] == "https://spdx.org/licenses/CC-BY-4.0"
    assert citation["license"] == archive["license"] == deposit["license"] == "CC-BY-4.0"
    assert {"doi", "date-released", "identifiers"}.isdisjoint(citation)
    preferred = citation["preferred-citation"]
    assert archived["paper"]["version"] == archive["version"] == deposit["version"] == "0.3.0"
    for field in ("version", "title", "authors", "doi", "date-released", "url"):
        assert preferred[field] == archive[field], field
    assert deposit["publication_date"] == str(archive["date-released"]) == "2026-07-15"
    assert archived["publication"]["doi"] == archive["doi"] == "10.5281/zenodo.21388457"
    concept = paper["publication"]["concept_doi"]
    assert concept == "10.5281/zenodo.21388456" == deposit["related_identifiers"][0]["identifier"]
    assert preferred["identifiers"][0]["value"] == concept == archived["publication"]["concept_doi"]
    assert current["related_identifiers"] == deposit["related_identifiers"]
