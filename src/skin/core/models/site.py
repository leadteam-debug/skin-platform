"""Site, location, and boundary models"""

from typing import Optional, List, Tuple
from datetime import datetime
from pydantic import Field

from .base import SKINBaseModel


class Location(SKINBaseModel):
    """Geographic location"""
    
    latitude: float = Field(ge=-90, le=90)
    longitude: float = Field(ge=-180, le=180)
    elevation_m: float = Field(default=0)
    timezone: str = "UTC"
    
    @property
    def coordinates(self) -> Tuple[float, float]:
        return (self.latitude, self.longitude)


class Boundary(SKINBaseModel):
    """Site boundary polygon"""
    
    vertices: List[Tuple[float, float]] = Field(default_factory=list)
    area_hectares: float = 0
    perimeter_meters: float = 0
    
    @property
    def vertex_count(self) -> int:
        return len(self.vertices)


class Topography(SKINBaseModel):
    """Site topography data"""
    
    avg_slope_percent: float = Field(default=0, ge=0)
    max_slope_percent: float = Field(default=0, ge=0)
    aspect: Optional[float] = Field(default=None, ge=0, le=360)
    elevation_min_m: float = 0
    elevation_max_m: float = 0
    elevation_mean_m: float = 0
    roughness: float = Field(default=0, ge=0, le=1)
    
    dem_file_path: Optional[str] = None
    dem_resolution_m: Optional[float] = None


class Site(SKINBaseModel):
    """Complete site information"""
    
    site_id: str
    name: str
    description: Optional[str] = None
    
    location: Optional[Location] = None
    boundary: Optional[Boundary] = None
    topography: Optional[Topography] = None
    
    solar_resource_ghi_kwh_per_m2: Optional[float] = None
    ambient_temp_min_c: Optional[float] = None
    ambient_temp_max_c: Optional[float] = None
    wind_speed_avg_mps: Optional[float] = None
    
    protected_areas: List[Boundary] = Field(default_factory=list)
    exclusion_zones: List[Boundary] = Field(default_factory=list)
    access_points: List[Tuple[float, float]] = Field(default_factory=list)
    
    survey_date: Optional[datetime] = None
    data_source: str = "user"
