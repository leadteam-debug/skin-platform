
from typing import Tuple, List
from ..schemas import WeatherRecord


class PhysicsValidator:
    SOLAR_CONSTANT = 1367
    
    def validate_timestamp(self, record: WeatherRecord) -> Tuple[bool, List[str]]:
        errors = []
        if record.ghi < record.dhi - 1:
            errors.append("GHI < DHI")
        if record.dni > self.SOLAR_CONSTANT + 10:
            errors.append("DNI exceeds solar constant")
        hour = record.timestamp.hour
        if hour < 6 or hour > 20:
            if record.ghi > 50:
                errors.append("Nighttime GHI > 50")
        if record.temp_air < -30 or record.temp_air > 60:
            errors.append("Temperature out of range")
        return len(errors) == 0, errors
