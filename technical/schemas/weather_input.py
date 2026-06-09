"""Contract for weather data entering the technical domain"""
from pydantic import BaseModel, Field, ConfigDict
from datetime import datetime
from typing import List, Optional
import pandas as pd

class WeatherInput(BaseModel):
    """Canonical weather input - NO EXCEPTIONS"""
    
    model_config = ConfigDict(json_schema_extra={
        "example": {
            "timestamp": ["2025-01-01T00:00:00", "2025-01-01T01:00:00"],
            "ghi": [0.0, 50.2],
            "dhi": [0.0, 30.1],
            "dni": [0.0, 120.5],
            "temp_air": [5.0, 6.2],
            "wind_speed": [2.1, 2.5],
            "source": "TMY",
            "latitude": 40.7128,
            "longitude": -74.0060
        }
    })
    
    # Required fields
    timestamp: List[datetime] = Field(..., description="UTC timestamps")
    ghi: List[float] = Field(..., description="Global Horizontal Irradiance W/m2")
    dhi: List[float] = Field(..., description="Diffuse Horizontal Irradiance W/m2")
    dni: List[float] = Field(..., description="Direct Normal Irradiance W/m2")
    temp_air: List[float] = Field(..., description="Ambient temperature °C")
    wind_speed: List[float] = Field(..., description="Wind speed m/s")
    
    # Metadata
    source: str = Field(..., description="TMY, ERA5, local_weather_station")
    latitude: float = Field(..., ge=-90, le=90)
    longitude: float = Field(..., ge=-180, le=180)
    elevation: Optional[float] = Field(None, description="meters above sea level")
    
    def to_dataframe(self) -> pd.DataFrame:
        """Convert to pandas for PVLIB"""
        return pd.DataFrame({
            'ghi': self.ghi,
            'dhi': self.dhi,
            'dni': self.dni,
            'temp_air': self.temp_air,
            'wind_speed': self.wind_speed
        }, index=self.timestamp)

class SiteConfig(BaseModel):
    """Site technical specifications"""
    name: str
    latitude: float = Field(..., ge=-90, le=90)
    longitude: float = Field(..., ge=-180, le=180)
    altitude: float = Field(0, description="meters")
    timezone: str = Field("UTC", description="IANA timezone")
    albedo: float = Field(0.2, ge=0, le=1, description="Ground reflectance")

class SystemAssumptions(BaseModel):
    """Technical system parameters"""
    module_type: str = Field("mono_si", description="mono_si, poly_si, cdte")
    module_tilt: float = Field(..., ge=0, le=90, description="degrees from horizontal")
    module_azimuth: float = Field(180, ge=0, le=360, description="degrees from north")
    capacity_dc: float = Field(..., gt=0, description="MW DC")
    inverter_efficiency: float = Field(0.96, ge=0.85, le=0.99)
    losses_total: float = Field(0.14, ge=0.05, le=0.30, description="total system losses %")
