from functools import lru_cache
from typing import Optional

from pydantic import BaseSettings, Field


class Settings(BaseSettings):
    """Configuration for the Ignis backend."""

    nasa_firms_api: str = Field(
        default="https://firms.modaps.eosdis.nasa.gov/api/area",
        description="Endpoint for NASA FIRMS hotspot data.",
    )
    weather_api: str = Field(
        default="https://api.open-meteo.com/v1/forecast",
        description="Weather API endpoint for local forecast data.",
    )
    vegetation_api: str = Field(
        default="https://example.com/vegetation",
        description="Placeholder endpoint for vegetation and soil moisture data.",
    )
    topography_dataset: Optional[str] = Field(
        default=None,
        description="Local path or remote endpoint for elevation/slope rasters.",
    )
    default_region: str = Field(
        default="California",
        description="Fallback region if none is specified in requests.",
    )
    grid_cell_km: int = Field(
        default=5,
        description="Size of the grid cell for aggregating IG Index values.",
    )
    cache_duration_hours: int = Field(
        default=6, description="How long to keep fused data before refreshing."
    )

    class Config:
        env_prefix = "IGNIS_"
        case_sensitive = False


@lru_cache()
def get_settings() -> Settings:
    return Settings()

