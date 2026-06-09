---
title: Simulation Module Contract
version: 1.0.0
code_version: 1.0.0
last_updated: 2026-05-21
evidence_links: ../evidence/index.md
status: approved
---

# Simulation Module Contract

## Purpose
Calculate PV performance using resolved parameters.

## Inputs
- PVLibProfile (from resolution module)
- WeatherInput (canonical format)

## Outputs
- Hourly AC/DC power (kW)
- Cell temperature (°C)
- Losses (%)

## Dependencies
- pvlib 0.15.1
- pandas 3.0.3

## Error Conditions
- Negative power (validation catches)
- Extreme cell temperatures

## Performance
- Full year: <5 seconds for 1MW plant
- Memory: <500 MB

## Related Documents
- [Resolution Contract](./resolution.md)
- [Evidence Package](../../evidence/index.md)
