"""PVLIB-based simulation - the technical truth engine"""
import pvlib
import pandas as pd
from technical.schemas.weather_input import WeatherInput, SiteConfig, SystemAssumptions

class PVSimulator:
    """Run PV simulation with validated inputs only"""

    def __init__(self):
        self.results_cache = {}

    def simulate(self,
                 weather: WeatherInput,
                 site: SiteConfig,
                 system: SystemAssumptions) -> pd.DataFrame:
        """
        Produce hourly PV output

        Returns DataFrame with:
        - poa_global: Plane of Array irradiance (W/m2)
        - cell_temperature: °C
        - dc_power: kW DC
        - ac_power: kW AC
        - losses: % of total
        """

        # Convert to pvlib format
        weather_df = weather.to_dataframe()

        # Calculate solar position
        solar_position = pvlib.solarposition.get_solarposition(
            weather_df.index,
            latitude=site.latitude,
            longitude=site.longitude,
            altitude=site.altitude,
            temperature=weather_df['temp_air']
        )

        # Calculate plane-of-array irradiance
        poa_irradiance = pvlib.irradiance.get_total_irradiance(
            surface_tilt=system.module_tilt,
            surface_azimuth=system.module_azimuth,
            solar_zenith=solar_position['zenith'],
            solar_azimuth=solar_position['azimuth'],
            dni=weather_df['dni'],
            ghi=weather_df['ghi'],
            dhi=weather_df['dhi'],
            albedo=site.albedo
        )

        # Temperature model (Sandia) with proper parameters
        from pvlib.temperature import TEMPERATURE_MODEL_PARAMETERS
        sapm_params = TEMPERATURE_MODEL_PARAMETERS['sapm'][system.module_type]
        cell_temperature = pvlib.temperature.sapm_cell(
            poa_global=poa_irradiance['poa_global'],
            temp_air=weather_df['temp_air'],
            wind_speed=weather_df['wind_speed'],
            **sapm_params
        )

        # DC power (simplified - use module specs in production)
        dc_power = poa_irradiance['poa_global'] * system.capacity_dc * 1000
        dc_power = dc_power * (1 - (cell_temperature - 25) * 0.004)  # Temp coefficient

        # AC power with losses
        ac_power = dc_power * system.inverter_efficiency * (1 - system.losses_total)

        results = pd.DataFrame({
            'poa_global': poa_irradiance['poa_global'],
            'cell_temperature': cell_temperature,
            'dc_power_kw': dc_power / 1000,
            'ac_power_kw': ac_power / 1000,
            'losses_pct': system.losses_total * 100
        }, index=weather_df.index)

        self.results_cache[id(weather)] = results
        return results

    def get_annual_metrics(self, results: pd.DataFrame) -> dict:
        """Extract key technical KPIs"""
        return {
            'annual_energy_mwh': results['ac_power_kw'].sum() / 1000,
            'capacity_factor_pct': (results['ac_power_kw'].sum() / (8760 * results['ac_power_kw'].max())) * 100,
            'peak_power_kw': results['ac_power_kw'].max(),
            'hours_at_peak': (results['ac_power_kw'] > results['ac_power_kw'].max() * 0.9).sum()
        }
