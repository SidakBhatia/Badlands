from datetime import datetime
from typing import Dict, List, Optional

from pydantic import BaseModel, Field


class GridCell(BaseModel):
    """
    Represents a spatial cell tracked by Ignis.

    The `id` is algorithmically generated in the repository based on lat/lon centroid
    and grid size.
    """

    id: str
    latitude: float
    longitude: float
    area_km2: float


class SatelliteObservation(BaseModel):
    source: str
    confidence: str
    brightness: float
    observed_at: datetime
    latitude: float
    longitude: float


class WeatherSnapshot(BaseModel):
    temperature_c: float
    humidity: float
    wind_speed_kph: float
    wind_direction_deg: float
    precipitation_mm: float
    recorded_at: datetime
    provider: str


class VegetationSnapshot(BaseModel):
    fuel_moisture: float = Field(
        ..., description="0–1 scale where lower values indicate drier fuels."
    )
    soil_moisture: float = Field(..., description="0–1 scale.")
    vegetation_type: str
    recorded_at: datetime
    provider: str


class TopographySnapshot(BaseModel):
    elevation_m: float
    slope_deg: float
    aspect_deg: float
    source: str


class FusionInputs(BaseModel):
    cell: GridCell
    satellite: List[SatelliteObservation]
    weather: WeatherSnapshot
    vegetation: VegetationSnapshot
    topography: TopographySnapshot
    crowd_hazards: Optional[List[Dict]] = Field(
        default=None,
        description="Community hazard reports relevant to the cell.",
    )


class FusedCell(BaseModel):
    inputs: FusionInputs
    ig_index: float = Field(..., ge=0, le=10)
    risk_level: str
    guidance: str
    updated_at: datetime = Field(default_factory=datetime.utcnow)

