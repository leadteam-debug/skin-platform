---
title: System Architecture Overview
owner: technical_team
module: architecture
version: 1.0.0
last_updated: 2026-05-21
source_code: /technical/, /assumptions/
evidence_links: ../evidence/architecture_validation.md
status: approved
---

# System Architecture Overview

## High-Level Design

SKIN uses a **layered, contract-driven architecture** where each module has:
- Clear inputs/outputs (Pydantic schemas)
- Versioned state (assumption store)
- Independent testability
- No hidden dependencies

## Layer 1: Assumption Management

**Purpose**: Single source of truth for all scenario parameters

**Components**:
- `assumptions/schema.py` - Pydantic models
- `assumptions/validator.py` - Business rule validation
- `assumptions/store.py` - Versioned JSON storage

**Key Feature**: Immutable versions - changes create new bundles, never mutate

**Input**: User-provided parameters (site, technology, losses)
**Output**: Versioned AssumptionBundle

## Layer 2: Technology Resolution

**Purpose**: Convert business labels to engineering parameters

**Components**:
- `technical/resolution/technology.py` - Module type mapping
- `technical/resolution/temperature.py` - SAPM parameter resolution

**Key Feature**: Unsupported types fail fast with clear error

**Input**: AssumptionBundle
**Output**: PVLibProfile (engine-ready config)

## Layer 3: Simulation Engine

**Purpose**: Deterministic PV performance calculation

**Components**:
- `technical/simulation/pv_engine_v2.py` - Clean simulator
- `pvlib` - Core physics library
- `PySAM` - Bridge to finance layer

**Key Feature**: No business logic - pure physics

**Input**: PVLibProfile + WeatherInput
**Output**: Hourly AC/DC power, losses, temperature

## Layer 4: Validation & Quality

**Purpose**: Ensure outputs are physically plausible

**Components**:
- `technical/validation/validator.py` - Range checks
- `technical/validation/reference_comparator.py` - Regression tests

**Key Feature**: Blocks bad outputs before finance consumption

**Input**: Simulation results
**Output**: Pass/fail + violation report

## Data Flow Diagram

─────────────────────────────────────────────────────────────────┐
│ EXTERNAL INPUTS │
│ (Weather CSV, API, User Parameters) │
└─────────────────────┬───────────────────────────────────────────┘
↓
┌─────────────────────────────────────────────────────────────────┐
│ ASSUMPTION LAYER │
│ ┌──────────────┐ ┌──────────────┐ ┌──────────────┐ │
│ │ Schema │→│ Validator │→│ Store │ │
│ │ (Pydantic) │ │ (Business) │ │ (Versioned) │ │
│ └──────────────┘ └──────────────┘ └──────────────┘ │
└─────────────────────┬───────────────────────────────────────────┘
↓
┌─────────────────────────────────────────────────────────────────┐
│ RESOLUTION LAYER │
│ ┌──────────────┐ ┌──────────────┐ │
│ │ Technology │→│ Temperature │ │
│ │ Mapper │ │ Resolver │ │
│ └──────────────┘ └──────────────┘ │
└─────────────────────┬───────────────────────────────────────────┘
↓
┌─────────────────────────────────────────────────────────────────┐
│ SIMULATION LAYER │
│ ┌──────────────┐ ┌──────────────┐ ┌──────────────┐ │
│ │ Solar Pos │→│ Irradiance │→│ Temperature │ │
│ │ (pvlib) │ │ (pvlib) │ │ (pvlib) │ │
│ └──────────────┘ └──────────────┘ └──────────────┘ │
│ ↓ ↓ ↓ │
│ ┌──────────────────────────────────────────────────┐ │
│ │ AC/DC Power Calculation │ │
│ └──────────────────────────────────────────────────┘ │
└─────────────────────┬───────────────────────────────────────────┘
↓
┌─────────────────────────────────────────────────────────────────┐
│ VALIDATION LAYER │
│ ┌──────────────┐ ┌──────────────┐ │
│ │ Range │→│ Reference │ │
│ │ Checks │ │ Comparison │ │
│ └──────────────┘ └──────────────┘ │
└─────────────────────┬───────────────────────────────────────────┘
↓
┌─────────────────────────────────────────────────────────────────┐
│ OUTPUTS │
│ (AC Power, Losses, Temperature, SAM Bundle) │
└─────────────────────────────────────────────────────────────────┘

## Module Dependencies

| Module | Depends On | Used By |
|--------|-----------|---------|
| Assumptions | None | Resolution, Validation |
| Resolution | Assumptions | Simulation |
| Simulation | Resolution, Weather | Validation |
| Validation | Simulation | Finance, Reporting |

## Failure Modes & Mitigations

| Failure | Detection | Mitigation |
|---------|-----------|------------|
| Invalid assumptions | Validator rejects | Clear error message |
| Unsupported module type | Resolution fails | Supported list provided |
| Missing weather data | Normalization flags | Interpolation + warning |
| Physical implausibility | Validation blocks | Reject before finance |

## Performance Characteristics

- **Full year simulation**: < 5 seconds (1 MW plant)
- **Memory usage**: < 500 MB for 8760 hours
- **Concurrency**: 4 parallel simulations supported

## Security & Compliance

- No network calls during simulation (offline capable)
- All inputs validated before processing
- Versioned audit trail of all assumption changes
- No hardcoded credentials in codebase

## Related Documentation

- [Assumptions Module Contract](../contracts/assumptions.md)
- [Resolution Module Contract](../contracts/resolution.md)
- [Simulation Module Contract](../contracts/simulation.md)
- [Evidence Package](../evidence/index.md)

---
*Last updated: 2026-05-21 | Version 1.0.0*
