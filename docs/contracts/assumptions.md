---
title: Assumptions Module Contract
version: 1.0.0
code_version: 1.0.0
last_updated: 2026-05-21
evidence_links: ../evidence/index.md
status: approved
---

# Assumptions Module Contract

## Purpose
Single source of truth for all scenario inputs.

## Inputs
- Site coordinates (latitude, longitude, elevation)
- Technology parameters (module type, tilt, capacity)
- Loss assumptions (soiling, shading, availability)

## Outputs
- Versioned AssumptionBundle (JSON)
- Validation report
- Change log entry

## Dependencies
- Pydantic 2.13.4
- Python 3.12+

## Error Conditions
- Invalid latitude/longitude
- Total loss outside 5-30% range
- Missing required fields

## Related Documents
- [Architecture Overview](../architecture/system_overview.md)
- [Evidence Package](../../evidence/index.md)
