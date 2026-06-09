"""Bring external weather data into the technical domain"""
import pandas as pd
from pathlib import Path
from technical.schemas.weather_input import WeatherInput

def load_tmy_csv(filepath: Path) -> WeatherInput:
    """
    Load TMY (Typical Meteorological Year) CSV into canonical format
    
    Expected CSV columns: 
    Timestamp, GHI, DHI, DNI, Temp, WindSpeed
    """
    df = pd.read_csv(filepath)
    
    # TODO: Map your specific CSV columns
    # This is where you adapt YOUR data format
    
    return WeatherInput(
        timestamp=pd.to_datetime(df['Timestamp']),
        ghi=df['GHI'].tolist(),
        dhi=df['DHI'].tolist(),
        dni=df['DNI'].tolist(),
        temp_air=df['Temp'].tolist(),
        wind_speed=df['WindSpeed'].tolist(),
        source=filepath.name,
        latitude=40.7128,  # Extract from metadata
        longitude=-74.0060
    )

def load_from_api(endpoint: str, api_key: str) -> WeatherInput:
    """Future: pull from weather API"""
    raise NotImplementedError("API ingestion coming after CSV works")
    
def validate_weather_range(data: WeatherInput) -> bool:
    """Basic sanity checks on incoming data"""
    assert min(data.ghi) >= -10, "GHI negative not possible"
    assert max(data.ghi) <= 1500, "GHI exceeds extraterrestrial"
    assert len(data.timestamp) == len(set(data.timestamp)), "Duplicate timestamps"
    return True
