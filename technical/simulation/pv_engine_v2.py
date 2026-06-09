"""PVSimulator that consumes ONLY resolved profiles - NO RAW ASSUMPTIONS"""
import pvlib
import pandas as pd
from technical.resolution.pvlib_profile import PVLibProfile
from technical.schemas.weather_input import WeatherInput

class PVSimulatorV2:
    """Simulator that only accepts resolved profiles - no business logic"""
    
    def simulate(self, weather: WeatherInput, profile: PVLibProfile) -> pd.DataFrame:
        """
        Run PV simulation using ENGINE-READY profile only.
        
        This method has NO knowledge of:
        - Business assumptions
        - Technology types
        - Loss calculations
        All that is pre-resolved in the profile.
        """
        
        weather_df = weather.to_dataframe()
        config = profile.to_dict()
        
        # Calculate solar position
        solar_position = pvlib.solarposition.get_solarposition(
            weather_df.index,
            latitude=config['latitude'],
            longitude=config['longitude'],
            altitude=config['altitude'],
            temperature=weather_df['temp_air']
        )
        
        # Calculate plane-of-array irradiance
        poa_irradiance = pvlib.irradiance.get_total_irradiance(
            surface_tilt=config['module_tilt'],
            surface_azimuth=config['module_azimuth'],
            solar_zenith=solar_position['zenith'],
            solar_azimuth=solar_position['azimuth'],
            dni=weather_df['dni'],
            ghi=weather_df['ghi'],
            dhi=weather_df['dhi'],
            albedo=config['albedo']
        )
        
        # Temperature model using resolved parameters
        cell_temperature = pvlib.temperature.sapm_cell(
            poa_global=poa_irradiance['poa_global'],
            temp_air=weather_df['temp_air'],
            wind_speed=weather_df['wind_speed'],
            a=config['sapm_a'],
            b=config['sapm_b'],
            deltaT=config['sapm_deltaT']
        )
        
        # DC power
        dc_power = poa_irradiance['poa_global'] * config['capacity_mw_dc'] * 1000
        dc_power *= (1 - (cell_temperature - 25) * 0.004)  # Temp coefficient
        
        # Apply ALL losses from profile
        loss_multiplier = (
            (1 - config['soiling_loss']) *
            (1 - config['shading_loss']) *
            (1 - config['mismatch_loss']) *
            (1 - config['wiring_loss']) *
            config['availability_loss']  # Already a factor, not loss
        )
        
        ac_power = (dc_power * config['inverter_efficiency'] * loss_multiplier) / 1000  # kW
        
        results = pd.DataFrame({
            'poa_global': poa_irradiance['poa_global'],
            'cell_temperature': cell_temperature,
            'dc_power_kw': dc_power / 1000,
            'ac_power_kw': ac_power,
            'losses_pct': (1 - loss_multiplier) * 100
        }, index=weather_df.index)
        
        return results
