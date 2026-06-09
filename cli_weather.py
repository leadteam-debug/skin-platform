#!/usr/bin/env python3
"""CLI for weather module."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))

import click
from datetime import datetime
from weather import WeatherPipeline, WeatherRequest


@click.group()
def cli():
    """SKIN Weather CLI - Multi-source weather validation."""
    pass


@cli.command()
@click.option('--lat', required=True, type=float, help='Latitude')
@click.option('--lon', required=True, type=float, help='Longitude')
@click.option('--days', default=7, help='Number of days to fetch')
@click.option('--name', default='location', help='Location name')
def validate(lat, lon, days, name):
    """Validate weather data for a location."""
    click.echo(f"🌤️  Validating weather for {name} ({lat}, {lon})...")
    
    pipeline = WeatherPipeline()
    request = WeatherRequest(
        location_id=name,
        latitude=lat,
        longitude=lon,
        start_date=datetime(2024, 1, 1),
        end_date=datetime(2024, 1, min(7, days))
    )
    
    response = pipeline.request_weather(request)
    
    click.echo(f"\n📊 Results:")
    click.echo(f"   Status: {response.status.value}")
    click.echo(f"   Confidence: {response.confidence:.1%}")
    
    if response.dataset:
        click.echo(f"   Records: {len(response.dataset.records)}")
        click.echo(f"   Annual GHI: {response.dataset.annual_ghi_kwh:.0f} kWh/m²")
        # Safely get average_temp
        avg_temp = getattr(response.dataset, 'average_temp', None)
        if avg_temp is not None:
            click.echo(f"   Avg Temp: {avg_temp:.1f}°C")
        else:
            # Calculate manually
            temps = [r.temp_air for r in response.dataset.records]
            avg_temp = sum(temps) / len(temps) if temps else 0
            click.echo(f"   Avg Temp: {avg_temp:.1f}°C")
    
    if response.provenance:
        click.echo(f"\n🔍 Sources used: {', '.join([s.value for s in response.provenance.sources_used])}")
        
        if response.provenance.is_bankable:
            click.echo("✅ Weather is BANKABLE (≥90% confidence)")
        else:
            click.echo("⚠️  Weather is PROVISIONAL (<90% confidence)")
    
    # Show sample of first few records
    if response.dataset and response.dataset.records:
        click.echo("\n📋 Sample data (first 3 hours):")
        for i, record in enumerate(response.dataset.records[:3]):
            click.echo(f"   {record.timestamp.strftime('%Y-%m-%d %H:00')}: "
                      f"GHI={record.ghi:.0f} W/m², "
                      f"Temp={record.temp_air:.1f}°C")


@cli.command()
@click.option('--bundle-id', required=True, help='Assumption bundle ID')
@click.option('--version', default=None, type=int, help='Bundle version (default: latest)')
def enrich(bundle_id, version):
    """Enrich an assumption bundle with weather data."""
    from weather.integration import WeatherAssumptionIntegrator
    
    click.echo(f"🔧 Enriching bundle '{bundle_id}' with weather data...")
    integrator = WeatherAssumptionIntegrator()
    
    try:
        bundle = integrator.enrich_bundle_with_weather(bundle_id, version)
        click.echo(f"✅ Bundle enriched successfully")
    except Exception as e:
        click.echo(f"❌ Error: {e}")


if __name__ == "__main__":
    cli()
