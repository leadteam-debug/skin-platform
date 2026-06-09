#!/usr/bin/env python3
"""Create realistic test data for Namibia 50MW solar project."""
import json
import pandas as pd
import numpy as np
from datetime import datetime, timedelta
from pathlib import Path

def create_namibia_weather():
    """Create synthetic TMY data for Windhoek, Namibia (22.57°S, 17.08°E)."""
    dates = pd.date_range('2024-01-01 00:00:00', '2024-12-31 23:00:00', freq='H')
    
    # Realistic solar profile for Namibia (desert climate)
    hour_of_year = dates.hourofyear
    hour_of_day = dates.hour
    
    # Clear sky model approximation
    solar_altitude = np.sin(2 * np.pi * (hour_of_day - 6) / 24)  # Peak at noon
    solar_altitude = np.maximum(0, solar_altitude)
    
    # Seasonal variation (summer peak Dec-Jan in southern hemisphere)
    seasonal = 1 + 0.3 * np.cos(2 * np.pi * (hour_of_year - 350) / 365)  # Peak Dec
    
    ghi = 1000 * solar_altitude * seasonal * np.random.uniform(0.85, 1.0, len(dates))
    dni = ghi * 0.85  # High direct normal for desert
    dhi = ghi * 0.15
    
    # Temperature (hot days, cool nights)
    temp_air = 25 + 15 * solar_altitude - 5 * seasonal + np.random.normal(0, 2, len(dates))
    wind_speed = 5 + 3 * np.random.random(len(dates))
    
    df = pd.DataFrame({
        'ghi': ghi,
        'dni': dni,
        'dhi': dhi,
        'temp_air': temp_air,
        'wind_speed': wind_speed
    }, index=dates)
    
    df.to_csv('data/weather/namibia_windhoek_tmy.csv')
    print(f"✅ Created weather file: data/weather/namibia_windhoek_tmy.csv")
    print(f"   Average GHI: {df['ghi'].mean():.1f} W/m²")
    print(f"   Annual GHI: {df['ghi'].sum() / 1000:.0f} kWh/m²")
    return df

def create_assumption_bundle():
    """Create a complete assumption bundle for Namibia 50MW project."""
    from assumptions.schema import (
        AssumptionBundle, SiteAssumptions, TechnologyAssumptions,
        FinancialAssumptions, LegalAssumptions
    )
    from assumptions.store import AssumptionStore
    
    bundle = AssumptionBundle(
        bundle_id="namibia_50mw_solar",
        version=1,
        created_at=datetime.now().isoformat(),
        site=SiteAssumptions(
            name="Namibia Solar Park",
            latitude=-22.57,
            longitude=17.08,
            elevation=1700,
            timezone="Africa/Windhoek",
            albedo=0.25,
            terrain="flat_desert"
        ),
        technology=TechnologyAssumptions(
            module_type="mono_si",
            inverter_type="string",
            mounting_type="single_axis",
            module_tilt=20,
            module_azimuth=180,
            capacity_mw=50,
            module_model="JKM565N-72HL4-V",
            inverter_model="SUN2000-200KTL-H2"
        ),
        financial=FinancialAssumptions(
            discount_rate=0.10,
            debt_equity_ratio=0.70,
            debt_interest_rate=0.08,
            debt_tenor_years=15,
            tax_rate=0.25,
            depreciation_years=20
        ),
        legal=LegalAssumptions(
            ppa_term_years=20,
            ppa_price_usd_per_mwh=45.0,
            ppa_escalation=0.01,
            jurisdiction="Namibia",
            permit_status="advanced"
        )
    )
    
    store = AssumptionStore(Path("assumptions/store"))
    store.save(bundle)
    print(f"✅ Created assumption bundle: {bundle.bundle_id} v{bundle.version}")
    return bundle

def create_finance_config():
    """Create finance configuration for Namibia project."""
    config = {
        "project_name": "Namibia Solar Park",
        "currency": "USD",
        "revenue": {
            "ppa_price_usd_per_mwh": 45.00,
            "ppa_escalation_rate": 0.01,
            "merchant_price_usd_per_mwh": 35.00,
            "merchant_percentage": 0.10,
            "curtailment_rate": 0.02,
            "carbon_credit_usd_per_ton": 8.00
        },
        "capex": {
            "total_capex_usd": 55_000_000,  # $1.1M per MW
            "capex_per_kw_usd": 1100,
            "module_cost_usd": 20_000_000,
            "inverter_cost_usd": 5_000_000,
            "balance_of_system_usd": 15_000_000,
            "engineering_procurement_construction_usd": 10_000_000,
            "development_cost_usd": 3_000_000,
            "contingency_percentage": 0.10,
            "construction_months": 18,
            "drawdown_profile": [0.1, 0.15, 0.25, 0.25, 0.15, 0.10]
        },
        "opex": {
            "fixed_opex_usd_per_kw_per_year": 18.00,
            "variable_opex_usd_per_mwh": 3.50,
            "insurance_usd_per_year": 250_000,
            "land_lease_usd_per_year": 50_000,
            "admin_overhead_usd_per_year": 100_000,
            "opex_escalation_rate": 0.02
        },
        "debt": {
            "debt_percentage": 0.70,
            "interest_rate_nominal": 0.075,
            "tenor_years": 15,
            "grace_period_years": 2,
            "repayment_type": "annuity",
            "dscr_target": 1.35,
            "dscr_min": 1.25,
            "concessional_loan_percentage": 0.20,
            "concessional_interest_rate": 0.035,
            "grace_period_concessional": 5
        },
        "equity": {
            "equity_percentage": 0.30,
            "target_irr_percentage": 0.14,
            "dividend_payout_ratio": 0.60,
            "holding_period_years": 20,
            "investors": [
                {"name": "Development Bank of Namibia", "percentage": 0.40, "hurdle": 0.10},
                {"name": "Private Equity Fund", "percentage": 0.60, "hurdle": 0.16}
            ]
        },
        "tax": {
            "corporate_tax_rate": 0.25,
            "tax_holiday_years": 5,
            "depreciation_method": "straight_line",
            "depreciation_years": 20,
            "investment_tax_credit_percentage": 0.10,
            "withholding_tax_rate": 0.10,
            "vat_rate": 0.15,
            "vat_recoverable_percentage": 1.0
        },
        "esg": {
            "grid_emission_factor_kg_co2_per_mwh": 550,
            "land_use_hectares": 150,
            "biodiversity_impact_score": 2,
            "water_usage_m3_per_mwh": 0.3,
            "jobs_direct_construction": 200,
            "jobs_direct_operations": 15,
            "jobs_indirect": 50,
            "local_content_percentage": 0.65,
            "gender_diversity_target": 0.30,
            "community_investment_usd_per_year": 100_000,
            "indigenous_land_impact": False,
            "esg_reporting_standard": "GRI"
        },
        "macro": {
            "inflation_rate": 0.045,
            "discount_rate_nominal": 0.10,
            "currency": "USD",
            "fx_rate_to_usd": 1.0,
            "fx_escalation_rate": 0.02,
            "gdp_growth_rate": 0.04,
            "sovereign_credit_rating": "BB",
            "country_risk_premium": 0.03
        },
        "labor_capital": {
            "labor_intensity_ratio": 0.30,
            "capital_intensity_ratio": 0.70,
            "local_labor_percentage": 0.80,
            "skill_development_training_usd": 500_000,
            "union_coverage_percentage": 0.15,
            "wage_premium_vs_regional": 0.10
        }
    }
    
    with open('data/projects/namibia_50mw_finance.json', 'w') as f:
        json.dump(config, f, indent=2)
    print(f"✅ Created finance config: data/projects/namibia_50mw_finance.json")
    return config

if __name__ == "__main__":
    create_namibia_weather()
    create_assumption_bundle()
    create_finance_config()
    print("\n🎯 Test data ready! Run:")
    print("   python3 cli.py finance --bundle namibia_50mw_solar --version 1 --weather data/weather/namibia_windhoek_tmy.csv --finance-config data/projects/namibia_50mw_finance.json --dashboard")
