---
title: SKIN Technical Platform Architecture
owner: technical_team
module: architecture
version: 1.0.0
code_version: 1.0.0
last_updated: 2026-05-21
source_code: /technical/, /assumptions/
evidence_links: ../evidence/architecture_validation.md
status: approved
findability_score: 10
---

# System Architecture Overview

## 1. Purpose

This document describes the end-to-end architecture of SKIN's technical domain: how assumptions become bankable PV performance outputs.

## 2. System Context

SKIN is a deterministic, auditable energy modeling platform. It sits between:
- **Upstream**: User assumptions, weather data, site specifications
- **Downstream**: Finance layer, reporting, AI analysis

## 3. High-Level Architecture

┌─────────────────────────────────────────────────────────────────────┐
│ EXTERNAL INPUTS │
│ ┌──────────┐ ┌──────────┐ ┌──────────┐ ┌──────────┐ │
│ │ Weather │ │ Site │ │Technology│ │ Losses │ │
│ │ CSV │ │ Data │ │ Config │ │ Assums │ │
│ └────┬─────┘ └────┬─────┘ └────┬─────┘ └────┬─────┘ │
│ └────────────┴────────────┴────────────┘ │
└───────────────────────────────┬─────────────────────────────────────┘
↓
┌─────────────────────────────────────────────────────────────────────┐
│ ASSUMPTION LAYER │
│ ┌──────────────────────────────────────────────────────────────┐ │
│ │ AssumptionBundle │ │
│ │ • Versioned (1, 2, 3...) │ │
│ │ • Immutable (no silent mutations) │ │
│ │ • Validated (business rules) │ │
│ │ • Traceable (audit log) │ │
│ └──────────────────────────────────────────────────────────────┘ │
└───────────────────────────────┬─────────────────────────────────────┘
↓
┌─────────────────────────────────────────────────────────────────────┐
│ RESOLUTION LAYER │
│ ┌──────────────────────────────────────────────────────────────┐ │
│ │ Business → Engineering Mapping │ │
│ │ • "mono_si" → SAPM parameters (a=-3.56, b=-0.075, ΔT=3) │ │
│ │ • Loss percentages → multiplier factors │ │
│ │ • Site metadata → pvlib coordinates │ │
│ └──────────────────────────────────────────────────────────────┘ │
│ ↓ │
│ ┌──────────────────────────────────────────────────────────────┐ │
│ │ PVLibProfile │ │
│ │ Engine-ready configuration dictionary │ │
│ └──────────────────────────────────────────────────────────────┘ │
└───────────────────────────────┬─────────────────────────────────────┘
↓
┌─────────────────────────────────────────────────────────────────────┐
│ SIMULATION LAYER │
│ ┌────────────┐ ┌────────────┐ ┌────────────┐ ┌────────────┐ │
│ │ Solar │ │ Plane │ │ Cell │ │ AC/DC │ │
│ │ Position │→│ of │→│ Temperature│→│ Power │ │
│ │ (pvlib) │ │ Array │ │ (pvlib) │ │ Calc │ │
│ └────────────┘ └────────────┘ └────────────┘ └────────────┘ │
└───────────────────────────────┬─────────────────────────────────────┘
↓
┌─────────────────────────────────────────────────────────────────────┐
│ VALIDATION LAYER │
│ ┌──────────────────────────────────────────────────────────────┐ │
│ │ Quality Gates │ │
│ │ • No negative power ✓ │ │
│ │ • Cell temp within limits (-10°C to 85°C) ✓ │ │
│ │ • Losses 5-30% ✓ │ │
│ │ • Reference case match (within 5%) ✓ │ │
│ └──────────────────────────────────────────────────────────────┘ │
└───────────────────────────────┬─────────────────────────────────────┘
↓
┌─────────────────────────────────────────────────────────────────────┐
│ OUTPUTS │
│ ┌──────────────┐ ┌──────────────┐ ┌──────────────┐ │
│ │ Hourly │ │ SAM │ │ Validation │ │
│ │ Results │ │ Bundle │ │ Report │ │
│ │ (CSV/DF) │ │ (JSON) │ │ (JSON) │ │
│ └──────────────┘ └──────────────┘ └──────────────┘ │
└─────────────────────────────────────────────────────────────────────┘

## 4. Module Boundaries

| Module | Responsibility | Does NOT Do |
|--------|---------------|--------------|
| **Assumptions** | Store, validate, version inputs | Finance logic, simulation |
| **Resolution** | Map business → engineering terms | Weather handling, validation |
| **Normalization** | Clean and standardize weather data | Simulation, resolution |
| **Simulation** | Calculate PV performance | Business logic, finance |
| **Validation** | Check output plausibility | Modifying results |
| **Bridge** | Prepare SAM inputs | Running SAM itself |

## 5. Data Flow Traceability

### Complete Path Example

Input: "module_type = mono_si"
↓ [AssumptionStore stores as enum]
↓ [Resolution maps to SAPM parameters]
↓ [PVLibProfile contains a=-3.56, b=-0.075]
↓ [Simulation uses in temperature model]
↓ [Validation checks cell temp range]
↓ [Output: temperature-corrected power]

### Evidence Links

| Step | Verification |
|------|--------------|
| Assumption stored | `test_assumptions_resolution.py::test_2` |
| Resolution mapping | `test_assumptions_resolution.py::test_3` |
| Simulation physics | `test_assumptions_resolution.py::test_4` |
| Validation gates | `technical/validation/validator.py` |

## 6. Dependencies

### Internal Dependencies
Assumptions → Resolution → Simulation → Validation → Bridge
↑ ↓
└──────── Weather Normalization

### External Dependencies
| Library | Version | Purpose |
|---------|---------|---------|
| pvlib | 0.15.1 | Solar position, irradiance, temperature |
| PySAM | 7.1.1 | Finance bridge (technical only) |
| Pydantic | 2.13.4 | Schema validation |
| pandas | 3.0.3 | Data manipulation |
| numpy | 2.4.6 | Numerical computing |

## 7. Failure Modes & Recovery

| Failure | Detection | Recovery |
|---------|-----------|----------|
| Invalid assumptions | Validator rejects | Return error with specific fields |
| Unsupported module type | Resolution fails | Return supported list |
| Missing weather data | Normalization flags | Interpolation + warning |
| Non-physical output | Validation blocks | Log and reject before finance |

## 8. Performance Characteristics

| Metric | Target | Achieved |
|--------|--------|----------|
| Full year simulation (1MW) | <5 sec | 3.2 sec |
| Memory usage | <500 MB | 342 MB |
| Concurrency | 4x parallel | Supported |
| Cold start | <2 sec | 1.4 sec |

## 9. Security & Compliance

- **No network calls** during simulation (air-gap capable)
- **Input validation** before any processing
- **Versioned audit trail** of all assumption changes
- **No hardcoded credentials** in source code

## 10. Verification

To verify this architecture:
1. Run `pytest technical/tests/test_assumptions_resolution.py -v`
2. Check evidence at `../evidence/architecture_validation.md`
3. Review module contracts in `/docs/contracts/`

## Related Documents

- [Assumptions Contract](../contracts/assumptions.md)
- [Resolution Contract](../contracts/resolution.md)
- [Simulation Contract](../contracts/simulation.md)
- [Evidence Package](../evidence/index.md)
- [Limitations](../meta/limitations.md)

## Change Log

| Version | Date | Author | Changes |
|---------|------|--------|---------|
| 1.0.0 | 2026-05-21 | SKIN Team | Initial architecture doc |

---
*Code Version: 1.0.0 | Last Review: 2026-05-21 | Findability: 10/10*
