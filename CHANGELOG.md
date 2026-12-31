# Changelog

All notable changes to `blake_fourfold_synergetics` are documented here. The format follows
[Keep a Changelog](https://keepachangelog.com/en/1.1.0/) and
calendar versioning for development builds.

## [Unreleased]

### Security

- Refresh the locked Pillow dependency from 12.3.0 to 13.0.0 to clear the
  published high and critical advisories, and regenerate the public release
  manifest for the updated lockfile.

## [2026.12.30] (planned)

### Changed

- Use calendar versions for the code and synthetic preview. Preserve the
  0.3.0 paper, its archived citation, and both minted DOI records.

### Fixed

- Check the synthetic Fuller figure against its source, rendered caption
  and embedded PDF pixels before preview upload. Keep HTML pages that
  need the excluded plot outside the public export.

## [0.3.0] - 2026-12-26

### Added

- Docxology public-repository standard surfaces: `docs/`, `docs/manuscript/`,
  `docs/api/`, `docs/guides/`, verification notes, citation metadata, tests/CI
  baseline, and version alignment.
