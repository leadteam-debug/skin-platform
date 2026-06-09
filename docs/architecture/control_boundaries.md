---
title: Architecture Boundaries
version: 1.0.0
code_version: 1.0.0
last_updated: 2026-05-21
status: approved
---

# Architecture Boundaries

## Control Plane vs Data Plane Separation

┌─────────────────────────────────────────────────────────────────────────┐
│ CONTROL PLANE │
│ Orchestrates, manages, and observes - NO business logic │
├─────────────────────────────────────────────────────────────────────────┤
│ • Master Orchestrator - Coordinates workflow │
│ • Scenario Registry - Stores scenario metadata │
│ • Policy Manager - Applies tiers, quotas, SLAs │
│ • Evidence Manager - Links runs to documentation │
│ • Audit Logger - Records all actions │
└─────────────────────────────────────────────────────────────────────────┘
│
▼
┌─────────────────────────────────────────────────────────────────────────┐
│ DATA PLANE │
│ Executes business logic - NO orchestration concerns │
├─────────────────────────────────────────────────────────────────────────┤
│ • Weather Ingestion - Load and canonicalize weather │
│ • Resolution Engine - Map assumptions to parameters │
│ • Simulation Engine - PVLIB computations │
│ • Validation Engine - Check output plausibility │
│ • SAM Bridge - Prepare finance bundles │
└──────────────────────

## Layer Responsibilities

| Layer | Responsibility | Does NOT Do |
|-------|---------------|--------------|
| Control Plane | Orchestrate, manage, observe | Physics, calculations |
| Data Plane | Execute business logic | Scheduling, quotas, persistence |

## Module Ownership Map

| Module | Owner | Dependencies |
|--------|-------|--------------|
| Orchestrator | Control Plane | Registry, Policy, Data Plane |
| Scenario Registry | Control Plane | Store |
| Policy Manager | Control Plane | None |
| Evidence Manager | Control Plane | Documentation |
| Weather Ingestion | Data Plane | None |
| Resolution Engine | Data Plane | Assumptions |
| Simulation Engine | Data Plane | Resolution |
| Validation Engine | Data Plane | Simulation |
| SAM Bridge | Data Plane | Validation |

## Service Tier Policy

| Tier | Quota (runs/day) | Priority | SLA Response | Audit Retention |
|------|------------------|----------|--------------|-----------------|
| Free | 10 | Low | Best effort | 7 days |
| Pro | 500 | Medium | 1 hour | 30 days |
| Enterprise | Unlimited | High | 15 min | 1 year |

## Release Criteria Template

```yaml
release_gate:
  module_contract_tests: required_pass
  orchestrator_integration: required_pass
  tier_sla_tests: required_pass_for_production
  regression_tests: required_pass
  performance_tests: required_pass_for_batch
  documentation_checks: required_pass
  evidence_links: required_pass
Traceability Matrix
Requirement	Test	Evidence
Control/Data separation	test_control_boundaries	architecture_boundaries.md
No module role duplication	test_module_boundaries	module_ownership_map.md
Testable outcomes	test_coverage	evidence/index.md
Release criteria defined	release_gate_check	changelog.md
Acceptance Criteria
✅ Each layer has written responsibility
✅ No module duplicates another module's role
✅ All work items have testable outcomes
✅ Release criteria are defined before implementation
