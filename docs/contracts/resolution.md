---
title: Resolution Module Contract
version: 1.0.0
code_version: 1.0.0
last_updated: 2026-05-21
evidence_links: ../evidence/index.md
status: approved
---

# Resolution Module Contract

## Purpose
Convert business-facing assumptions to engineering parameters.

## Inputs
- AssumptionBundle (from assumptions module)
- Module type (mono_si, poly_si, cdte, cigs)

## Outputs
- PVLibProfile with SAPM parameters
- Resolution log

## Dependencies
- pvlib 0.15.1

## Error Conditions
- Unsupported module type
- Missing temperature parameters

## Supported Mappings
| Business Label | SAPM a | SAPM b | SAPM deltaT |
|----------------|--------|--------|--------------|
| mono_si | -3.56 | -0.075 | 3.0 |
| poly_si | -3.56 | -0.075 | 3.0 |

## Related Documents
- [Assumptions Contract](./assumptions.md)
- [Evidence Package](../../evidence/index.md)
