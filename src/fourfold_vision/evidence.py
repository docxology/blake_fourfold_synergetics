"""Citation, provenance, upstream, and rights-gate validation."""

from __future__ import annotations

import json
import re
import hashlib
from pathlib import Path
from typing import Any, Iterable

import yaml

from .models import EpistemicStatus, EvidenceClaim, UpstreamPin

SHA_RE = re.compile(r"^[0-9a-f]{40}$")
DOI_RE = re.compile(r"^10\.\d{4,9}/\S+$")
URL_RE = re.compile(r"^https?://\S+$")
DATE_RE = re.compile(r"^\d{4}-\d{2}-\d{2}$")
LOCATOR_STATUS = {"verified", "reachable", "citation_only", "metadata_only"}
SOURCE_ROLES = {"primary", "secondary", "reception", "technical", "software", "institutional", "method", "rights", "formal", "generated"}


def load_yaml(path: str | Path) -> dict[str, Any]:
    with Path(path).open(encoding="utf-8") as handle:
        value = yaml.safe_load(handle) or {}
    if not isinstance(value, dict):
        raise ValueError(f"expected a mapping in {path}")
    return value


def sha256_file(path: str | Path) -> str:
    """Return a deterministic checksum for a provenance-bearing file."""

    digest = hashlib.sha256()
    with Path(path).open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def validate_citation_ledger(
    path: str | Path, required_keys: Iterable[str] = ()
) -> tuple[str, ...]:
    document = load_yaml(path)
    records = document.get("citations", [])
    errors: list[str] = []
    seen: set[str] = set()
    for index, record in enumerate(records):
        if not isinstance(record, dict):
            errors.append(f"citation {index} is not a mapping")
            continue
        key = record.get("key")
        if not key:
            errors.append(f"citation {index} has no key")
            continue
        if key in seen:
            errors.append(f"duplicate citation key: {key}")
        seen.add(key)
        for field in ("title", "kind"):
            if not record.get(field):
                errors.append(f"{key} missing {field}")
        if not record.get("doi") and not record.get("url") and not (record.get("author") and record.get("year")):
            errors.append(f"{key} has neither DOI/URL nor author/year provenance")
    missing = sorted(set(required_keys) - seen)
    errors.extend(f"missing required citation: {key}" for key in missing)
    return tuple(errors)


def load_evidence_claims(path: str | Path) -> tuple[EvidenceClaim, ...]:
    """Load the typed claim surface used by the evidence graph."""

    return tuple(
        EvidenceClaim(
            claim_id=record["id"],
            statement=record["statement"],
            source_keys=tuple(record.get("source_keys", [])),
            status=EpistemicStatus(record["status"]),
            rights_status=record["rights_status"],
            warrant_type=str(record.get("warrant_type", "")),
            locators=tuple(record.get("locators", [])),
            source_role=str(record.get("source_role", "")),
        )
        for record in load_yaml(path).get("claims", [])
    )


def validate_claim_ledger(path: str | Path, citation_keys: Iterable[str] = ()) -> tuple[str, ...]:
    document = load_yaml(path)
    known_citations = set(citation_keys)
    errors: list[str] = []
    seen: set[str] = set()
    for index, record in enumerate(document.get("claims", [])):
        if not isinstance(record, dict):
            errors.append(f"claim {index} is not a mapping")
            continue
        claim_id = record.get("id")
        if not claim_id:
            errors.append(f"claim {index} has no id")
            continue
        if claim_id in seen:
            errors.append(f"duplicate claim id: {claim_id}")
        seen.add(claim_id)
        for field in ("statement", "status", "rights_status", "warrant_type", "source_role"):
            if not record.get(field):
                errors.append(f"{claim_id} missing {field}")
        try:
            EpistemicStatus(record.get("status"))
        except (TypeError, ValueError):
            errors.append(f"{claim_id} has invalid epistemic status")
        if not record.get("source_keys"):
            errors.append(f"{claim_id} has no source keys")
        locators = record.get("locators")
        if not isinstance(locators, list) or not locators or any(not str(locator).strip() for locator in locators):
            errors.append(f"{claim_id} must have non-empty locators")
        for source_key in record.get("source_keys", []):
            if known_citations and source_key not in known_citations:
                errors.append(f"{claim_id} cites unknown source: {source_key}")
    return tuple(errors)


def validate_source_ledger(path: str | Path, citation_keys: Iterable[str] = ()) -> tuple[str, ...]:
    document = load_yaml(path)
    known_citations = set(citation_keys)
    errors: list[str] = []
    seen: set[str] = set()
    for index, record in enumerate(document.get("sources", [])):
        if not isinstance(record, dict):
            errors.append(f"source {index} is not a mapping")
            continue
        source_id = record.get("id")
        if not source_id:
            errors.append(f"source {index} has no id")
            continue
        if source_id in seen:
            errors.append(f"duplicate source id: {source_id}")
        seen.add(source_id)
        for field in ("category", "release", "citation_keys"):
            if not record.get(field):
                errors.append(f"{source_id} missing {field}")
        for source_key in record.get("citation_keys", []):
            if known_citations and source_key not in known_citations:
                errors.append(f"{source_id} cites unknown source: {source_key}")
    return tuple(errors)


def validate_fonds_manifest(path: str | Path, citation_keys: Iterable[str] = ()) -> tuple[str, ...]:
    document = load_yaml(path)
    known_citations = set(citation_keys)
    errors: list[str] = []
    seen: set[str] = set()
    for index, record in enumerate(document.get("fonds", [])):
        if not isinstance(record, dict):
            errors.append(f"fond {index} is not a mapping")
            continue
        fond_id = record.get("id")
        if not fond_id:
            errors.append(f"fond {index} has no id")
            continue
        if fond_id in seen:
            errors.append(f"duplicate fond id: {fond_id}")
        seen.add(fond_id)
        for field in ("kind", "path_or_repository", "citation_keys", "role", "source_scope"):
            if not record.get(field):
                errors.append(f"{fond_id} missing {field}")
        for source_key in record.get("citation_keys", []):
            if known_citations and source_key not in known_citations:
                errors.append(f"{fond_id} cites unknown source: {source_key}")
    return tuple(errors)


def validate_surface_manifest(path: str | Path, citation_keys: Iterable[str] = ()) -> tuple[str, ...]:
    document = load_yaml(path)
    known_citations = set(citation_keys)
    errors: list[str] = []
    seen: set[str] = set()
    for index, record in enumerate(document.get("surfaces", [])):
        if not isinstance(record, dict):
            errors.append(f"surface {index} is not a mapping")
            continue
        upstream = record.get("upstream")
        if not upstream:
            errors.append(f"surface {index} has no upstream")
            continue
        if upstream in seen:
            errors.append(f"duplicate surface upstream: {upstream}")
        seen.add(upstream)
        for field in ("source_paths", "api_symbols", "citation_keys", "purpose"):
            if not record.get(field):
                errors.append(f"{upstream} surface missing {field}")
        for source_key in record.get("citation_keys", []):
            if known_citations and source_key not in known_citations:
                errors.append(f"{upstream} surface cites unknown source: {source_key}")
    return tuple(errors)


#: The private corpus's section metadata manifest, and the committed stand-in a
#: public build resolves instead.  The private file is gitignored and excluded
#: from the public release (``data/public_release_allowlist.yaml``, rights id
#: ``fuller_section_metadata_manifest``), so no public checkout can have it; the
#: stand-in carries the same schema, invents every identifier, size and blob sha,
#: and marks itself ``synthetic: true``.  Nothing writes either file.
PRIVATE_SECTION_MANIFEST = "data/fuller_section_manifest.yaml"
SYNTHETIC_SECTION_MANIFEST = "data/fuller_section_manifest.synthetic.yaml"


def private_section_manifest_path(project_root: str | Path) -> Path:
    """Resolve the section manifest: the private one when present, else the stand-in.

    Every caller resolves through here rather than naming either path, so there is
    one place where the substitution happens and a report can record which
    manifest it actually read.  A private build keeps the private file; a public
    build runs the same code over the committed stand-in.
    """
    root = Path(project_root)
    private = root / PRIVATE_SECTION_MANIFEST
    return private if private.is_file() else root / SYNTHETIC_SECTION_MANIFEST


def fuller_manifest_is_synthetic(path: Path, document: dict[str, Any]) -> bool:
    """Classify the selected input without letting a fixture claim private provenance."""
    return path.name == Path(SYNTHETIC_SECTION_MANIFEST).name or document.get("synthetic") is True


def fuller_aggregate_caption(synthetic: bool) -> str:
    if synthetic:
        return "RIGHTS — Synthetic fixture of invented section identifiers and byte sizes. It demonstrates aggregate rendering without describing the private Fuller corpus."
    return "RIGHTS — Aggregate of section identifiers and byte sizes from the local metadata-only Fuller manifest. The figure contains no section text or raw source figures."


def validate_private_section_manifest(path: str | Path) -> tuple[str, ...]:
    document = load_yaml(path)
    errors: list[str] = []
    if document.get("private") is not True:
        errors.append("private section manifest must be marked private")
    if document.get("release") != "metadata_only":
        errors.append("private section manifest must use metadata_only release")
    seen: set[str] = set()
    for index, record in enumerate(document.get("sections", [])):
        if not isinstance(record, dict):
            errors.append(f"private section {index} is not a mapping")
            continue
        section_id = record.get("id")
        if not section_id:
            errors.append(f"private section {index} has no id")
            continue
        if section_id in seen:
            errors.append(f"duplicate private section id: {section_id}")
        seen.add(section_id)
        if not SHA_RE.fullmatch(str(record.get("blob_sha", ""))):
            errors.append(f"{section_id} has invalid blob SHA")
        try:
            size_bytes = int(record.get("size_bytes", 0))
        except (TypeError, ValueError):
            size_bytes = 0
            errors.append(f"{section_id} has non-integer byte size")
        if size_bytes <= 0:
            errors.append(f"{section_id} has no positive byte size")
    return tuple(errors)


def validate_cover_manifest(path: str | Path) -> tuple[str, ...]:
    """Validate the rights and checksum boundary for the editorial cover asset."""

    manifest_path = Path(path)
    document = load_yaml(manifest_path)
    cover = document.get("cover", {})
    errors: list[str] = []
    required = (
        "id",
        "source_asset",
        "output_asset",
        "generated_by",
        "source_sha256",
        "rights_status",
        "release_posture",
        "alt_text",
        "visual_provenance",
    )
    errors.extend(f"cover missing {field}" for field in required if not cover.get(field))
    if cover.get("rights_status") != "generated_project_asset":
        errors.append("cover must be marked generated_project_asset")
    if cover.get("use") != "cover_and_graphical_abstract":
        errors.append("cover must be marked cover_and_graphical_abstract")
    if not cover.get("display_role"):
        errors.append("cover missing display_role")
    expected_sha = str(cover.get("source_sha256", ""))
    if not re.fullmatch(r"[0-9a-f]{64}", expected_sha):
        errors.append("cover has invalid SHA-256")
    root = manifest_path.parents[1]
    source = root / str(cover.get("source_asset", ""))
    output = root / str(cover.get("output_asset", ""))
    for label, asset in (("source", source), ("output", output)):
        if not asset.is_file():
            errors.append(f"cover {label} asset missing: {asset}")
    if source.is_file() and expected_sha and sha256_file(source) != expected_sha:
        errors.append("cover source checksum does not match manifest")
    if source.is_file() and output.is_file() and sha256_file(source) != sha256_file(output):
        errors.append("cover source and output assets differ")
    return tuple(errors)


def validate_synergetics_university_ledger(
    path: str | Path, citation_keys: Iterable[str] = (), claim_ids: Iterable[str] = (), manuscript_sections: Iterable[str] = ()
) -> tuple[str, ...]:
    """Validate article-level roles and citation-only boundaries."""

    document = load_yaml(path)
    known = set(citation_keys)
    known_claims = set(claim_ids)
    known_sections = set(manuscript_sections)
    errors: list[str] = []
    if document.get("schema_version") != 1:
        errors.append("Synergetics University ledger must use schema_version 1")
    records = document.get("records", [])
    if not isinstance(records, list) or not records:
        return ("Synergetics University ledger has no records",)
    seen: set[str] = set()
    for index, record in enumerate(records):
        if not isinstance(record, dict):
            errors.append(f"Synergetics University record {index} is not a mapping")
            continue
        key = str(record.get("citation_key", ""))
        if not key:
            errors.append(f"Synergetics University record {index} has no citation_key")
            continue
        if key in seen:
            errors.append(f"duplicate Synergetics University citation key: {key}")
        seen.add(key)
        if known and key not in known:
            errors.append(f"Synergetics University ledger cites unknown source: {key}")
        for field in ("short_label", "url", "author", "year", "accessed", "role", "manuscript_sections", "claim_ids", "quote_locators"):
            if not record.get(field):
                errors.append(f"{key} missing {field}")
        if record.get("rights_status") != "citation_only":
            errors.append(f"{key} must be citation_only")
        if not URL_RE.fullmatch(str(record.get("url", ""))):
            errors.append(f"{key} has invalid URL")
        if not DATE_RE.fullmatch(str(record.get("accessed", ""))):
            errors.append(f"{key} has invalid accessed date")
        for claim_id in record.get("claim_ids", []):
            if known_claims and claim_id not in known_claims:
                errors.append(f"{key} cites unknown claim: {claim_id}")
        for section in record.get("manuscript_sections", []):
            if known_sections and section not in known_sections:
                errors.append(f"{key} names unknown manuscript section: {section}")
    if document.get("anchor_key") != "fullerconjecture2026":
        errors.append("Synergetics University ledger anchor must be fullerconjecture2026")
    return tuple(errors)


def validate_fuller_conjecture_metadata(
    citation_path: str | Path,
    synergetics_university_path: str | Path,
    bibliography_path: str | Path,
) -> tuple[str, ...]:
    """Fail closed if the golden-thread article is misattributed or undated."""

    expected_key = "fullerconjecture2026"
    expected_author = "Synergetics University"
    expected_date = "2026-07-14"
    expected_url = "https://synergeticsuniversity.substack.com/p/the-fuller-conjecture"
    errors: list[str] = []

    citations = load_yaml(citation_path).get("citations", [])
    citation = next((record for record in citations if record.get("key") == expected_key), None)
    if not isinstance(citation, dict):
        errors.append("Fuller Conjecture citation record is missing")
    else:
        if citation.get("author") != expected_author:
            errors.append("Fuller Conjecture citation author must be Synergetics University")
        if str(citation.get("publication_date", "")) != expected_date:
            errors.append("Fuller Conjecture citation date must be 2026-07-14")
        if citation.get("url") != expected_url:
            errors.append("Fuller Conjecture citation URL is not canonical")

    syu = load_yaml(synergetics_university_path)
    anchor = next((record for record in syu.get("records", []) if record.get("citation_key") == expected_key), None)
    if not isinstance(anchor, dict):
        errors.append("Fuller Conjecture Synergetics University record is missing")
    else:
        if anchor.get("author") != expected_author:
            errors.append("Fuller Conjecture Synergetics University author must be Synergetics University")
        if str(anchor.get("publication_date", "")) != expected_date:
            errors.append("Fuller Conjecture Synergetics University date must be 2026-07-14")
        if anchor.get("url") != expected_url:
            errors.append("Fuller Conjecture Synergetics University URL is not canonical")

    bibliography = Path(bibliography_path).read_text(encoding="utf-8")
    match = re.search(r"@(?:article|book|incollection|misc)\{" + expected_key + r",(?P<body>.*?)(?:\n\})", bibliography, re.DOTALL)
    if not match:
        errors.append("Fuller Conjecture bibliography entry is missing")
    else:
        body = match.group("body")
        if not re.search(r"author\s*=\s*\{\{Synergetics University\}\}", body):
            errors.append("Fuller Conjecture bibliography author must be Synergetics University")
        if not re.search(r"year\s*=\s*\{2026\}", body) or not re.search(r"day\s*=\s*\{14\}", body):
            errors.append("Fuller Conjecture bibliography date must identify 14 July 2026")
        if expected_url not in body:
            errors.append("Fuller Conjecture bibliography URL is not canonical")
    return tuple(errors)


def validate_locator_ledger(
    path: str | Path,
    citation_keys: Iterable[str] = (),
    claim_ids: Iterable[str] = (),
    manuscript_sections: Iterable[str] = (),
) -> tuple[str, ...]:
    """Validate source-level locators and distinguish reachability from verification."""

    document = load_yaml(path)
    known_citations = set(citation_keys)
    known_claims = set(claim_ids)
    known_sections = set(manuscript_sections)
    errors: list[str] = []
    if document.get("schema_version") != 1:
        errors.append("locator ledger must use schema_version 1")
    if not DATE_RE.fullmatch(str(document.get("audit_date", ""))):
        errors.append("locator ledger has no valid audit_date")
    records = document.get("locators", [])
    if not isinstance(records, list) or not records:
        required = set(document.get("required_citation_keys", []))
        errors.append("locator ledger has no records")
        errors.extend(f"missing required source locator: {key}" for key in sorted(required))
        return tuple(errors)
    seen: set[str] = set()
    for index, record in enumerate(records):
        if not isinstance(record, dict):
            errors.append(f"locator {index} is not a mapping")
            continue
        key = str(record.get("citation_key", ""))
        if not key:
            errors.append(f"locator {index} has no citation_key")
            continue
        if key in seen:
            errors.append(f"duplicate locator citation key: {key}")
        seen.add(key)
        if known_citations and key not in known_citations and not key.startswith("project_"):
            errors.append(f"locator names unknown citation: {key}")
        for field in ("source_role", "source_status", "canonical", "stable_locator", "quote_locator", "rights_status", "claim_ids", "manuscript_sections"):
            if not record.get(field):
                errors.append(f"{key} missing {field}")
        if record.get("source_role") not in SOURCE_ROLES:
            errors.append(f"{key} has invalid source_role")
        if record.get("source_status") not in LOCATOR_STATUS:
            errors.append(f"{key} has invalid source_status")
        canonical = str(record.get("canonical", ""))
        if not (URL_RE.fullmatch(canonical) or len(canonical) >= 8):
            errors.append(f"{key} canonical source is not a URL or edition reference")
        if record.get("source_status") == "verified" and not record.get("retrieval_sha256"):
            errors.append(f"{key} verified web/source record has no retrieval checksum")
        if record.get("retrieval_sha256") and not re.fullmatch(r"[0-9a-f]{64}", str(record["retrieval_sha256"])):
            errors.append(f"{key} has invalid retrieval checksum")
        if record.get("rights_status") not in {"citation_only", "public_domain", "public_code", "metadata_only_private", "generated_project_asset"}:
            errors.append(f"{key} has invalid rights_status")
        for claim_id in record.get("claim_ids", []):
            if known_claims and claim_id not in known_claims:
                errors.append(f"{key} locator names unknown claim: {claim_id}")
        for section in record.get("manuscript_sections", []):
            if known_sections and section not in known_sections:
                errors.append(f"{key} locator names unknown manuscript section: {section}")
    required = set(document.get("required_citation_keys", []))
    errors.extend(f"missing required source locator: {key}" for key in sorted(required - seen))
    located_claims = {claim_id for record in records if isinstance(record, dict) for claim_id in record.get("claim_ids", [])}
    required_claims = set(document.get("required_claim_ids", []))
    errors.extend(f"missing required claim locator: {claim_id}" for claim_id in sorted(required_claims - located_claims))
    return tuple(errors)


def validate_anchor_baseline(path: str | Path, manuscript_dir: str | Path) -> tuple[str, ...]:
    """Ensure explicit anchors remain unique and preserve the release baseline."""

    document = load_yaml(path)
    errors: list[str] = []
    if document.get("schema_version") != 1:
        errors.append("anchor baseline must use schema_version 1")
    baseline = tuple(document.get("anchors", []))
    if not baseline or len(set(baseline)) != len(baseline):
        errors.append("anchor baseline must contain unique anchors")
    actual: list[str] = []
    for file_path in sorted(Path(manuscript_dir).glob("*.md")):
        if file_path.name in {"AGENTS.md", "README.md", "SYNTAX.md"}:
            continue
        for line in file_path.read_text(encoding="utf-8").splitlines():
            match = re.match(r"^#\s+.+?\s+\{#([^}]+)\}$", line)
            if match:
                actual.append(match.group(1))
    if len(set(actual)) != len(actual):
        errors.append("manuscript anchors are not unique")
    if set(baseline) - set(actual):
        errors.append("a baseline manuscript anchor was deleted")
    if "current_anchors" not in document:
        errors.append("anchor baseline does not record current_anchors")
    elif tuple(document.get("current_anchors") or ()) != tuple(actual):
        errors.append("anchor baseline current_anchors do not match manuscript")
    return tuple(errors)


def validate_title_map(path: str | Path, manuscript_dir: str | Path) -> tuple[str, ...]:
    """Ensure the title map exactly describes manuscript headings."""

    document = load_yaml(path)
    errors: list[str] = []
    entries = document.get("titles", [])
    expected: list[tuple[str, int, str, str | None]] = []
    seen_anchors: set[str] = set()
    for index, entry in enumerate(entries):
        if not isinstance(entry, dict):
            errors.append(f"title map entry {index} is not a mapping")
            continue
        file_name = str(entry.get("file", ""))
        level = entry.get("level")
        title = str(entry.get("title", ""))
        anchor = entry.get("anchor")
        if not file_name or level not in (1, 2) or not title:
            errors.append(f"title map entry {index} is incomplete")
            continue
        if level == 1 and not anchor:
            errors.append(f"title map H1 entry {index} has no preserved anchor")
        if anchor and anchor in seen_anchors:
            errors.append(f"title map repeats anchor: {anchor}")
        if anchor:
            seen_anchors.add(str(anchor))
        file_path = Path(manuscript_dir) / file_name
        if not file_path.is_file():
            errors.append(f"title map file missing: {file_name}")
            continue
        expected.append((file_name, int(level), title, str(anchor) if anchor else None))
    actual: list[tuple[str, int, str, str | None]] = []
    for file_path in sorted(Path(manuscript_dir).glob("*.md")):
        if file_path.name in {"AGENTS.md", "README.md", "SYNTAX.md"}:
            continue
        for line in file_path.read_text(encoding="utf-8").splitlines():
            match = re.match(r"^(#{1,2})\s+(.+?)(?:\s+\{#([^}]+)\})?$", line)
            if match:
                actual.append((file_path.name, len(match.group(1)), match.group(2).strip(), match.group(3)))
    if expected != actual:
        errors.append("title map does not exactly match manuscript H1/H2 order")
    return tuple(errors)


def validate_publication_config(path: str | Path) -> tuple[str, ...]:
    """Validate forthcoming DOI, ORCID, and configured cover metadata."""

    document = load_yaml(path)
    errors: list[str] = []
    paper = document.get("paper", {})
    authors = document.get("authors", [])
    publication = document.get("publication", {})
    if not isinstance(paper, dict) or not isinstance(paper.get("cover"), dict):
        errors.append("paper.cover metadata is missing")
    else:
        image = str(paper["cover"].get("image", ""))
        if image != "../../output/figures/fourfold_vision_cover.png":
            errors.append("paper.cover.image must point to the canonical output cover")
        if paper["cover"].get("role") != "cover_and_graphical_abstract":
            errors.append("paper.cover.role must be cover_and_graphical_abstract")
    if not isinstance(authors, list) or not authors:
        errors.append("publication config has no authors")
    else:
        for author in authors:
            orcid = str(author.get("orcid", "")) if isinstance(author, dict) else ""
            if not re.fullmatch(r"\d{4}-\d{4}-\d{4}-\d{4}", orcid):
                errors.append("author ORCID must be a bare 16-digit ORCID identifier")
    if not isinstance(publication, dict):
        errors.append("publication config is not a mapping")
    else:
        doi = str(publication.get("doi", ""))
        status = publication.get("doi_status")
        if status == "forthcoming":
            if doi != "":
                errors.append("forthcoming publication DOI must remain empty until minted")
        elif status == "minted":
            if not re.fullmatch(r"10\.5281/zenodo\.\d+", doi):
                errors.append("minted publication DOI must be a valid Zenodo DOI (10.5281/zenodo.<id>)")
            concept = str(publication.get("concept_doi", ""))
            if concept and not re.fullmatch(r"10\.5281/zenodo\.\d+", concept):
                errors.append("publication concept_doi must be a valid Zenodo DOI when present")
        else:
            errors.append("publication DOI status must be 'forthcoming' or 'minted'")
        if not publication.get("repository_url"):
            errors.append("publication repository_url is missing")
        if not publication.get("doi_migration"):
            errors.append("publication DOI migration instructions are missing")
    return tuple(errors)


def validate_bibliography(
    citation_path: str | Path, bibliography_path: str | Path, manuscript_dir: str | Path | None = None
) -> tuple[str, ...]:
    """Ensure ledger citations and manuscript citation tokens resolve in BibTeX."""

    citations = load_yaml(citation_path).get("citations", [])
    ledger_keys = {record.get("key") for record in citations if isinstance(record, dict)}
    bib = Path(bibliography_path).read_text(encoding="utf-8")
    defined = set(re.findall(r"@(?:article|book|incollection|misc)\{([a-z][a-z0-9_]+)", bib))
    errors = [
        f"citation missing from bibliography: {record['key']}"
        for record in citations
        if isinstance(record, dict) and record.get("key") not in defined
    ]
    if manuscript_dir is not None:
        excluded = {"AGENTS.md", "README.md", "SYNTAX.md"}
        source = "\n".join(path.read_text(encoding="utf-8") for path in Path(manuscript_dir).glob("*.md") if path.name not in excluded)
        used = set(re.findall(r"@([a-z][a-z0-9_]+)", source)) - {"fig", "sec", "eq", "tbl"}
        errors.extend(f"manuscript citation missing from bibliography: {key}" for key in sorted(used - defined))
        errors.extend(f"manuscript citation missing from ledger: {key}" for key in sorted(used - ledger_keys))
    return tuple(errors)


def validate_upstream_manifest(path: str | Path) -> tuple[str, ...]:
    document = load_yaml(path)
    pins = document.get("upstreams", [])
    errors: list[str] = []
    seen: set[str] = set()
    for index, pin in enumerate(pins):
        if not isinstance(pin, dict):
            errors.append(f"upstream {index} is not a mapping")
            continue
        name = pin.get("name")
        if not name:
            errors.append(f"upstream {index} has no name")
            continue
        if name in seen:
            errors.append(f"duplicate upstream: {name}")
        seen.add(name)
        for field in ("repository", "commit", "license", "source_scope", "selected_surface"):
            if not pin.get(field):
                errors.append(f"{name} missing {field}")
        if pin.get("repository") and not URL_RE.fullmatch(str(pin["repository"])):
            errors.append(f"{name} repository is not an HTTP(S) URL")
        if pin.get("source_scope") not in {"public", "private"}:
            errors.append(f"{name} has invalid source scope")
        if not SHA_RE.fullmatch(str(pin.get("commit", ""))):
            errors.append(f"{name} does not have a 40-character commit pin")
    return tuple(errors)


def validate_upstream_metadata_audit(
    path: str | Path,
    upstream_manifest_path: str | Path,
    citation_path: str | Path,
) -> tuple[str, ...]:
    """Check that DOI resolution is explicit, current, and tied to project pins.

    The audit deliberately permits more than one DOI per upstream: a paper and
    its companion software release are different citable objects. It fails if
    the manuscript-facing canonical DOI drifts from either the citation ledger
    or the upstream manifest, which prevents a README/release discrepancy from
    being silently normalized during rendering.
    """

    document = load_yaml(path)
    pins = {record.get("name"): record for record in load_yaml(upstream_manifest_path).get("upstreams", [])}
    citations = {record.get("key"): record for record in load_yaml(citation_path).get("citations", [])}
    errors: list[str] = []
    if document.get("schema_version") != 1:
        errors.append("upstream metadata audit must use schema_version 1")
    if not DATE_RE.fullmatch(str(document.get("verified_on", ""))):
        errors.append("upstream metadata audit has no verification date")
    seen: set[str] = set()
    for index, audit in enumerate(document.get("audits", [])):
        if not isinstance(audit, dict):
            errors.append(f"metadata audit {index} is not a mapping")
            continue
        name = audit.get("upstream")
        if not name:
            errors.append(f"metadata audit {index} has no upstream")
            continue
        if name in seen:
            errors.append(f"duplicate metadata audit upstream: {name}")
        seen.add(name)
        if name not in pins:
            errors.append(f"metadata audit names unknown upstream: {name}")
        citation_key = audit.get("citation_key")
        if citation_key not in citations:
            errors.append(f"{name} metadata audit names unknown citation: {citation_key}")
        canonical = audit.get("canonical_record", {})
        canonical_doi = str(canonical.get("doi", ""))
        if not DOI_RE.fullmatch(canonical_doi):
            errors.append(f"{name} metadata audit has invalid canonical DOI")
        if not canonical.get("record_type") or not canonical.get("title") or not canonical.get("basis"):
            errors.append(f"{name} metadata audit canonical record is incomplete")
        if pins.get(name, {}).get("doi") != canonical_doi:
            errors.append(f"{name} canonical DOI does not match upstream manifest")
        if citations.get(citation_key, {}).get("doi") != canonical_doi:
            errors.append(f"{name} canonical DOI does not match citation ledger")
        verification_urls = audit.get("verification_urls", [])
        if not verification_urls or not any(canonical_doi in str(url) for url in verification_urls):
            errors.append(f"{name} metadata audit has no canonical verification URL")
        companions = audit.get("companion_records", [])
        if not companions:
            errors.append(f"{name} metadata audit has no companion record inventory")
        for companion in companions:
            if not DOI_RE.fullmatch(str(companion.get("doi", ""))):
                errors.append(f"{name} has invalid companion DOI")
            for field in ("record_type", "title", "basis"):
                if not companion.get(field):
                    errors.append(f"{name} companion record missing {field}")
        observed = {record.get("doi") for record in audit.get("observed_identifiers", [])}
        if canonical_doi not in observed:
            errors.append(f"{name} audit does not record its canonical DOI as observed")
        if not audit.get("resolution") or audit.get("status") != "resolved":
            errors.append(f"{name} metadata audit is not resolved")
    expected = {name for name in pins if name in {"quadmath", "symergetics"}}
    errors.extend(f"missing metadata audit: {name}" for name in sorted(expected - seen))
    return tuple(errors)


def validate_rights_gate(
    path: str | Path, public_release: bool = True, excluded_ids: Iterable[str] = ()
) -> tuple[str, ...]:
    document = load_yaml(path)
    errors: list[str] = []
    excluded = set(excluded_ids)
    for index, record in enumerate(document.get("rights", [])):
        if not isinstance(record, dict):
            errors.append(f"rights record {index} is not a mapping")
            continue
        identifier = record.get("id", "<unnamed>")
        if identifier in excluded:
            continue
        visibility = record.get("visibility")
        raw_payload = bool(record.get("raw_payload", False))
        if visibility not in {"public_safe", "restricted", "private"}:
            errors.append(f"{identifier} has invalid visibility")
        if public_release and (visibility in {"private", "restricted"} or raw_payload):
            errors.append(f"{identifier} is not eligible for public release")
        if public_release and record.get("source_scope") in {"private", "restricted"}:
            errors.append(f"{identifier} has a non-public source scope")
        if not record.get("decision"):
            errors.append(f"{identifier} has no rights decision")
    return tuple(errors)


def write_provenance_manifest(
    upstream_path: str | Path,
    citation_path: str | Path,
    output_path: str | Path,
    project_root: str | Path | None = None,
) -> Path:
    upstream = load_yaml(upstream_path)
    citations = load_yaml(citation_path)
    manifest = {
        "schema_version": 1,
        "project": "blake_fourfold_synergetics",
        "upstreams": upstream.get("upstreams", []),
        "citation_keys": sorted(record["key"] for record in citations.get("citations", [])),
        "citation_count": len(citations.get("citations", [])),
        "private_payload_policy": "metadata_and_rights_cleared_aggregates_only",
    }
    if project_root is not None:
        root = Path(project_root)
        ledger_names = (
            "data/citation_ledger.yaml",
            "data/source_ledger.yaml",
            "data/rights_matrix.yaml",
            "data/argument_graph.yaml",
            "data/fonds_manifest.yaml",
            "data/fuller_section_manifest.yaml",
            "data/fuller_section_manifest.synthetic.yaml",
            "data/upstream_surface_manifest.yaml",
            "data/claim_ledger.yaml",
            "data/cover_manifest.yaml",
            "data/upstream_metadata_audit.yaml",
            "data/synergetics_university_ledger.yaml",
            "data/locator_ledger.yaml",
            "data/title_map.yaml",
            "data/anchor_baseline.yaml",
            "data/mappings/analogy_ablation.yaml",
            "data/public_release_allowlist.yaml",
            "output/figures/figure_registry.json",
        )
        manifest["ledger_checksums"] = {
            name: sha256_file(root / name) for name in ledger_names if (root / name).exists()
        }
        release_manifest = root / "output/reports/public_release_manifest.json"
        if release_manifest.exists():
            release = json.loads(release_manifest.read_text(encoding="utf-8"))
            manifest["public_release_manifest"] = {
                "path": "output/reports/public_release_manifest.json",
                "status": release.get("status"),
                "audit_date": release.get("audit_date"),
                "allowed_file_count": len(release.get("allowed_files", [])),
                "hash_policy": "kept outside ledger_checksums to avoid self-referential manifests",
            }
        metadata_path = root / "data/upstream_metadata_audit.yaml"
        if metadata_path.exists():
            metadata = load_yaml(metadata_path)
            manifest["upstream_metadata_audit"] = {
                "path": "data/upstream_metadata_audit.yaml",
                "verified_on": str(metadata.get("verified_on")),
                "canonical_dois": {
                    record["upstream"]: record["canonical_record"]["doi"]
                    for record in metadata.get("audits", [])
                },
            }
        claim_path = root / "data/claim_ledger.yaml"
        if claim_path.exists():
            manifest["claim_ids"] = [claim.claim_id for claim in load_evidence_claims(claim_path)]
        analysis_path = root / "output/data/upstream_analysis.json"
        if analysis_path.exists():
            manifest["analysis_artifact"] = {
                "path": "output/data/upstream_analysis.json",
                "sha256": sha256_file(analysis_path),
            }
        cover_manifest = root / "data/cover_manifest.yaml"
        cover_asset = root / "output/figures/fourfold_vision_cover.png"
        if cover_manifest.exists() and cover_asset.exists():
            manifest["cover_artifact"] = {
                "path": "output/figures/fourfold_vision_cover.png",
                "sha256": sha256_file(cover_asset),
            }
    output = Path(output_path)
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(json.dumps(manifest, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    return output


def pins_from_manifest(path: str | Path) -> tuple[UpstreamPin, ...]:
    return tuple(UpstreamPin(**pin) for pin in load_yaml(path).get("upstreams", []))
