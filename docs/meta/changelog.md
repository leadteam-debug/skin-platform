---
title: Change Log
version: 1.0.0
code_version: 1.0.0
last_updated: 2026-05-21
evidence_links: ../evidence/index.md
status: approved
---

# Change Log

## [1.0.0] - 2026-05-21

### Added
- Assumptions module with versioning
- Resolution layer for business→physics mapping
- Simulation engine V2
- Validation quality gates
- Complete test suite (5/5 passing)

### Fixed
- pvlib API compatibility
- pandas frequency string (H→h)
- Loss calculation logic

## Related Documents
- [Limitations](./limitations.md)
- [Evidence Package](../evidence/index.md)

## [1.0.1] - 2026-05-21

### Added
- Operating rule enforcement: Code → Contract → Evidence → Changelog
- Pre-commit hook for automatic compliance checking
- Change tracker script (`scripts/track_change.sh`)
- Compliance checker (`scripts/check_compliance.sh`)

### Changed
- Documentation now requires version alignment across all files
- Evidence links must point to existing files

### Fixed
- Evidence path resolution in all documentation files

