"""Convert raw weather data to canonical format"""
import numpy as np
from technical.schemas.weather_input import WeatherInput

class WeatherNormalizer:
    """One canonical form for all weather data"""
    
    def __init__(self, target_freq='h'):
        self.target_freq = target_freq
    
    def normalize(self, raw: WeatherInput) -> WeatherInput:
        """Apply all cleaning rules"""
        df = raw.to_dataframe()
        
        # 1. Resample to target frequency
        df = df.resample(self.target_freq).mean()
        
        # 2. Interpolate gaps (max 3 hours)
        df = df.interpolate(method='linear', limit=3)
        
        # 3. Forward/backward fill short gaps at edges
        df = df.bfill().ffill()
        
        # 4. Clip physical limits
        df['ghi'] = np.clip(df['ghi'], 0, 1400)
        df['dni'] = np.clip(df['dni'], 0, 1100)
        df['dhi'] = np.clip(df['dhi'], 0, 500)
        
        # 5. Flag unrealistic values
        df['quality_flag'] = (
            (df['ghi'] < 0) | (df['dni'] < 0) | (df['dhi'] < 0)
        ).astype(int)
        
        return WeatherInput(
            timestamp=df.index.tolist(),
            ghi=df['ghi'].tolist(),
            dhi=df['dhi'].tolist(),
            dni=df['dni'].tolist(),
            temp_air=df['temp_air'].tolist(),
            wind_speed=df['wind_speed'].tolist(),
            source=f"normalized_{raw.source}",
            latitude=raw.latitude,
            longitude=raw.longitude
        )
