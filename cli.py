#!/usr/bin/env python
"""
SKIN Command Line Interface
Entry point for all user interactions
"""
import click
import json
from pathlib import Path
from technical.master_orchestrator import SKINMasterOrchestrator
from assumptions.store import AssumptionStore
from assumptions.schema import AssumptionBundle


@click.group()
def cli():
    """SKIN - Solar Knowledge & Intelligence Nexus"""
    pass


@cli.command()
@click.option('--bundle', required=True, help='Bundle ID')
@click.option('--version', default=1, help='Bundle version')
@click.option('--weather', required=True, help='Weather CSV file')
@click.option('--output', default='results.json', help='Output file')
def run(bundle, version, weather, output):
    """Run a single scenario"""
    orchestrator = SKINMasterOrchestrator()
    result = orchestrator.run_scenario(bundle, version, Path(weather))
    
    with open(output, 'w') as f:
        json.dump(result.to_dict(), f, indent=2)
    
    click.echo(f"✅ Scenario complete: {result.annual_energy_mwh:.0f} MWh/year")
    click.echo(f"   Status: {result.status.value}")
    click.echo(f"   Results saved to: {output}")


@cli.command()
@click.option('--bundles', required=True, help='Comma-separated bundle:version pairs')
@click.option('--weather', required=True, help='Weather CSV file')
@click.option('--output', default='batch_results.json', help='Output file')
def batch(bundles, weather, output):
    """Run multiple scenarios in batch"""
    scenarios = []
    for item in bundles.split(','):
        if ':' in item:
            bundle_id, version = item.split(':')
            scenarios.append((bundle_id, int(version), Path(weather)))
        else:
            scenarios.append((item, 1, Path(weather)))
    
    orchestrator = SKINMasterOrchestrator()
    results = orchestrator.run_batch(scenarios, parallel=True)
    
    with open(output, 'w') as f:
        json.dump([r.to_dict() for r in results], f, indent=2)
    
    success_count = sum(1 for r in results if r.status.value == 'success')
    click.echo(f"✅ Batch complete: {success_count}/{len(results)} successful")
    click.echo(f"   Results saved to: {output}")


@cli.command()
@click.option('--bundle', required=True, help='Base bundle ID')
@click.option('--weather', required=True, help='Weather CSV file')
@click.option('--var', multiple=True, help='Variations (e.g., --var module_tilt=20,25,30)')
@click.option('--output', default='sensitivity_results.json', help='Output file')
def sensitivity(bundle, weather, var, output):
    """Run sensitivity analysis"""
    # Parse variations
    variations = {}
    for v in var:
        key, values = v.split('=')
        variations[key] = [float(x) for x in values.split(',')]
    
    # Load base bundle
    store = AssumptionStore()
    base_bundle = store.load(bundle, 1)
    
    # Generate combinations
    from itertools import product
    keys = list(variations.keys())
    values = list(variations.values())
    
    scenarios = []
    for combo in product(*values):
        modified = base_bundle.model_copy(deep=True)
        for i, key in enumerate(keys):
            if hasattr(modified.technology, key):
                setattr(modified.technology, key, combo[i])
        
        # Save as new version
        new_bundle = store.create_new_version(
            modified,
            f"Sensitivity: {dict(zip(keys, combo))}"
        )
        scenarios.append((new_bundle.bundle_id, new_bundle.version, Path(weather)))
    
    # Run all scenarios
    orchestrator = SKINMasterOrchestrator()
    results = orchestrator.run_batch(scenarios, parallel=True)
    
    with open(output, 'w') as f:
        json.dump([r.to_dict() for r in results], f, indent=2)
    
    click.echo(f"✅ Sensitivity complete: {len(results)} scenarios")
    click.echo(f"   Results saved to: {output}")


if __name__ == "__main__":
    cli()
@cli.command()
@click.option('--bundle', required=True, help='Assumption bundle ID')
@click.option('--version', default=1, help='Bundle version')
@click.option('--weather', required=True, help='Weather CSV file')
@click.option('--finance-config', default='finance_config.json', help='Finance assumptions JSON')
@click.option('--output', default='finance_results.json', help='Output file')
@click.option('--dashboard', is_flag=True, help='Generate dashboard outputs')
def finance(bundle, version, weather, finance_config, output, dashboard):
    """Run financial analysis for a scenario."""
    from finance.integration.technical_bridge import TechnicalToFinanceBridge
    from finance.models.cashflow import CashflowEngine
    from finance.models.debt import DebtEngine
    from finance.models.equity import EquityEngine
    from finance.unconventional.tax_revenue import TaxRevenueEngine
    from finance.unconventional.labor_capital import LaborCapitalEngine
    from finance.unconventional.environmental import EnvironmentalEngine
    from finance.outputs.dashboard import DashboardGenerator
    from finance.schemas.finance_inputs import (
        RevenueAssumptions, CapexAssumptions, OpexAssumptions,
        DebtAssumptions, EquityAssumptions, TaxAssumptions,
        ESGAssumptions, MacroAssumptions
    )
    
    # Load assumptions from bundle (existing code)
    # ... (use existing AssumptionStore)
    
    # Run technical engine (existing code)
    orchestrator = SKINMasterOrchestrator()
    technical_result = orchestrator.run_scenario(bundle, version, Path(weather))
    
    # Map technical to finance inputs
    finance_inputs = TechnicalToFinanceBridge.map(technical_result.to_dict())
    
    # Run finance engines (as above)
    # ...
    
    click.echo(f"💰 Finance analysis complete")
    click.echo(f"   Equity IRR: {equity.irr_percentage:.2%}")
    click.echo(f"   Min DSCR: {min(debt.dscr):.2f}")
    click.echo(f"   Results saved to: {output}")


@cli.command()
@click.option('--scenario1', required=True, help='First scenario bundle:version')
@click.option('--scenario2', required=True, help='Second scenario bundle:version')
@click.option('--weather', required=True, help='Weather CSV file')
@click.option('--output', default='comparison.json', help='Output file')
def compare(scenario1, scenario2, weather, output):
    """Compare two scenarios side by side."""
    # Run both scenarios and generate comparison dashboard
    # ...
    click.echo(f"📊 Comparison complete: {output}")

@cli.command()
@click.option('--bundle', required=True, help='Assumption bundle ID')
@click.option('--version', default=1, help='Bundle version')
@click.option('--weather', required=True, help='Weather CSV file')
@click.option('--finance-config', default='finance_config.json', help='Finance assumptions JSON')
@click.option('--output', default='finance_results.json', help='Output file')
@click.option('--dashboard', is_flag=True, help='Generate dashboard outputs')
def finance(bundle, version, weather, finance_config, output, dashboard):
    """Run financial analysis for a scenario."""
    import json
    from decimal import Decimal
    from pathlib import Path
    from finance.integration.technical_bridge import TechnicalToFinanceBridge
    from finance.models.cashflow import CashflowEngine
    from finance.models.debt import DebtEngine
    from finance.models.equity import EquityEngine
    from finance.unconventional.tax_revenue import TaxRevenueEngine
    from finance.unconventional.labor_capital import LaborCapitalEngine
    from finance.unconventional.environmental import EnvironmentalEngine
    from finance.outputs.dashboard import DashboardGenerator
    from finance.schemas.finance_inputs import (
        RevenueAssumptions, CapexAssumptions, OpexAssumptions,
        DebtAssumptions, EquityAssumptions, TaxAssumptions,
        ESGAssumptions, MacroAssumptions
    )
    
    # Load finance config
    with open(finance_config, 'r') as f:
        fin_cfg = json.load(f)
    
    # Create assumption objects
    revenue = RevenueAssumptions(**fin_cfg.get('revenue', {}))
    capex = CapexAssumptions(**fin_cfg.get('capex', {}))
    opex = OpexAssumptions(**fin_cfg.get('opex', {}))
    debt_assumptions = DebtAssumptions(**fin_cfg.get('debt', {}))
    equity_assumptions = EquityAssumptions(**fin_cfg.get('equity', {}))
    tax_assumptions = TaxAssumptions(**fin_cfg.get('tax', {}))
    esg_assumptions = ESGAssumptions(**fin_cfg.get('esg', {}))
    macro_assumptions = MacroAssumptions(**fin_cfg.get('macro', {}))
    
    # Run technical engine
    click.echo("🔧 Running technical simulation...")
    orchestrator = SKINMasterOrchestrator()
    technical_result = orchestrator.run_scenario(bundle, version, Path(weather))
    technical_dict = technical_result.to_dict()
    
    # Map technical to finance inputs
    click.echo("🔄 Mapping technical outputs to finance inputs...")
    finance_ready = TechnicalToFinanceBridge.map(technical_dict)
    finance_ready['capacity_kw'] = technical_dict.get('results', {}).get('capacity_kw', 1000)
    finance_ready['grid_emission_factor'] = esg_assumptions.grid_emission_factor_kg_co2_per_mwh / 1000
    
    # Run cashflow engine
    click.echo("💰 Generating cashflows...")
    cashflow_engine = CashflowEngine(revenue, capex, opex, macro_assumptions, finance_ready)
    cashflow = cashflow_engine.generate()
    
    # Run debt engine
    click.echo("🏦 Sizing debt...")
    debt_engine = DebtEngine(debt_assumptions, macro_assumptions)
    cfads = cashflow.net_cashflow
    debt_amount, debt_schedule = debt_engine.size_debt(capex.total_capex_usd, cfads)
    
    # Run equity engine
    click.echo("📈 Calculating equity returns...")
    equity_engine = EquityEngine(equity_assumptions, macro_assumptions)
    cf_after_debt = [cf - ds for cf, ds in zip(cashflow.net_cashflow, debt_schedule.debt_service)]
    equity_result = equity_engine.calculate(cf_after_debt, capex.total_capex_usd - debt_amount)
    
    # Run unconventional metrics
    click.echo("🌍 Calculating unconventional metrics...")
    tax_engine = TaxRevenueEngine(tax_assumptions, macro_assumptions)
    taxable_income = [max(0, float(r - o - i)) for r, o, i in zip(cashflow.revenue, cashflow.opex, debt_schedule.interest_paid)]
    tax_result = tax_engine.calculate(taxable_income, cashflow.revenue, cashflow.opex, cashflow.capex)
    
    labor_cap_cfg = fin_cfg.get('labor_capital', {})
    from finance.schemas.finance_inputs import LaborCapitalAssumptions
    labor_capital = LaborCapitalAssumptions(**labor_cap_cfg) if labor_cap_cfg else None
    
    if labor_capital:
        labor_engine = LaborCapitalEngine(labor_capital, esg_assumptions)
        labor_result = labor_engine.calculate(
            capex.total_capex_usd,
            opex.fixed_opex_usd_per_kw_per_year * Decimal(finance_ready.get('capacity_kw', 1000)),
            finance_ready.get('capacity_kw', 1000) / 1000
        )
    else:
        labor_result = None
    
    env_engine = EnvironmentalEngine(esg_assumptions)
    env_result = env_engine.calculate(
        float(finance_ready['annual_energy_mwh']),
        capex.total_capex_usd,
        opex.fixed_opex_usd_per_kw_per_year * Decimal(finance_ready.get('capacity_kw', 1000)),
        finance_ready.get('capacity_kw', 1000) / 1000
    )
    
    # Prepare output
    result = {
        "technical": {
            "annual_energy_mwh": float(finance_ready['annual_energy_mwh']),
            "capacity_factor_pct": finance_ready.get('capacity_factor', 0) * 100
        },
        "financial": {
            "total_capex_usd": float(capex.total_capex_usd),
            "debt_amount_usd": float(debt_amount),
            "equity_amount_usd": float(capex.total_capex_usd - debt_amount),
            "dscr_min": min([d for d in debt_schedule.dscr if d < 999]) if debt_schedule.dscr else 0,
            "dscr_avg": sum([d for d in debt_schedule.dscr if d < 999]) / len([d for d in debt_schedule.dscr if d < 999]) if debt_schedule.dscr else 0
        },
        "equity": {
            "irr_pct": equity_result.irr_percentage,
            "npv_usd": float(equity_result.npv_usd),
            "moic": equity_result.moic,
            "payback_years": equity_result.payback_years
        },
        "unconventional": {
            "tax_revenue_usd": float(tax_result.total_cumulative),
            "co2_avoided_tons_per_year": env_result.annual_co2_avoided_tons,
            "lifetime_co2_avoided_tons": env_result.lifetime_co2_avoided_tons,
            "lcoe_usd_per_mwh": env_result.lcoe_usd_per_mwh
        }
    }
    
    if labor_result:
        result["unconventional"]["jobs_per_mw"] = labor_result.jobs_per_mw
        result["unconventional"]["labor_intensity"] = labor_result.labor_intensity_ratio
    
    # Generate dashboard if requested
    if dashboard:
        click.echo("📊 Generating dashboard...")
        dashboard_gen = DashboardGenerator(f"Scenario_{bundle}", bundle)
        dashboard_output = dashboard_gen.generate(
            technical=finance_ready,
            cashflow=cashflow,
            debt=debt_schedule,
            equity=equity_result,
            tax=tax_result,
            labor_capital=labor_result if labor_result else None,
            environmental=env_result
        )
        dashboard_gen.save(dashboard_output, output.replace('.json', '_dashboard.json'))
    
    with open(output, 'w') as f:
        json.dump(result, f, indent=2)
    
    click.echo(f"\n✅ Finance analysis complete")
    click.echo(f"   📈 Equity IRR: {equity_result.irr_percentage:.2%}")
    click.echo(f"   🏦 Min DSCR: {result['financial']['dscr_min']:.2f}")
    click.echo(f"   💰 Tax Revenue: ${result['unconventional']['tax_revenue_usd']:,.0f}")
    click.echo(f"   🌍 CO2 Avoided: {env_result.annual_co2_avoided_tons:,.0f} tons/year")
    click.echo(f"   📁 Results saved to: {output}")
