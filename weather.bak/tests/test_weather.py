"""
Unit tests for weather ingestion pipeline.
"""

import unittest
from datetime import datetime
from ..validation.physics import PhysicsValidator
from ..schemas import WeatherRecord, QualityFlag


class TestPhysicsValidator(unittest.TestCase):
    
    def setUp(self):
        self.validator = PhysicsValidator()
    
    def test_valid_record_passes(self):
        record = WeatherRecord(
            timestamp=datetime(2024, 6, 21, 12, 0),
            ghi=850,
            dni=750,
            dhi=100,
            temp_air=25,
            wind_speed=5
        )
        result = self.validator.validate_record(record)
        self.assertTrue(result.is_valid)
        self.assertEqual(result.quality_flag, QualityFlag.HIGH_CONFIDENCE)
    
    def test_invalid_ghi_fails(self):
        record = WeatherRecord(
            timestamp=datetime(2024, 6, 21, 12, 0),
            ghi=2000,  # Too high
            dni=750,
            dhi=100,
            temp_air=25,
            wind_speed=5
        )
        result = self.validator.validate_record(record)
        self.assertFalse(result.is_valid)
        self.assertEqual(result.quality_flag, QualityFlag.PHYSICS_FAIL)
    
    def test_ghi_less_than_dhi_fails(self):
        record = WeatherRecord(
            timestamp=datetime(2024, 6, 21, 12, 0),
            ghi=50,
            dni=30,
            dhi=100,  # DHI > GHI (impossible)
            temp_air=25,
            wind_speed=5
        )
        result = self.validator.validate_record(record)
        self.assertFalse(result.is_valid)


if __name__ == "__main__":
    unittest.main()
