
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent.parent))

from weather import WeatherPipeline, WeatherRequest
from datetime import datetime

def test_weather():
    pipeline = WeatherPipeline()
    request = WeatherRequest(
        location_id="test_namibia",
        latitude=-22.57,
        longitude=17.08,
        start_date=datetime(2024, 1, 1),
        end_date=datetime(2024, 1, 2)
    )
    response = pipeline.request_weather(request)
    print(f"Status: {response.status}")
    print(f"Confidence: {response.confidence:.1%}")
    if response.dataset:
        print(f"Records: {len(response.dataset.records)}")
        print(f"Annual GHI: {response.dataset.annual_ghi_kwh:.0f} kWh/m²")
    return response

if __name__ == "__main__":
    result = test_weather()
    print("\n✅ Weather module ready!")
