from __future__ import annotations

import asyncio
from dataclasses import dataclass
from typing import List

import httpx

from ignis.config import get_settings
from ignis.data import nasa_firms, vegetation, weather, topography
from ignis.data.crowdsourced import HazardReport, store as hazard_store
from ignis.models.grid import (
    FusionInputs,
    GridCell,
    SatelliteObservation,
    TopographySnapshot,
    VegetationSnapshot,
    WeatherSnapshot,
)
from ignis.utils.geo import bounding_box_from_center, grid_cell_area


@dataclass
class IngestionResult:
    cell: GridCell
    satellites: List[SatelliteObservation]
    weather: WeatherSnapshot
    vegetation: VegetationSnapshot
    topo: TopographySnapshot
    hazards: List[HazardReport]


class DataIngestionService:
    """Fetch and normalize raw data sources for a region."""

    def __init__(self) -> None:
        self.settings = get_settings()

    async def gather_for_location(self, latitude: float, longitude: float) -> IngestionResult:
        north, south, east, west = bounding_box_from_center(
            latitude, longitude, self.settings.grid_cell_km
        )

        async with httpx.AsyncClient() as session:
            satellites_task = nasa_firms.fetch_hotspots(
                north=north, south=south, east=east, west=west, session=session
            )
            weather_task = weather.fetch_weather(
                latitude=latitude, longitude=longitude, session=session
            )
            vegetation_task = vegetation.fetch_vegetation(
                latitude=latitude, longitude=longitude, session=session
            )

            satellites, weather_snapshot, vegetation_snapshot = await asyncio.gather(
                satellites_task, weather_task, vegetation_task
            )

        topo_snapshot = await topography.fetch_topography(
            latitude=latitude,
            longitude=longitude,
            dataset_path=self.settings.topography_dataset,
        )

        cell = GridCell(
            id=f"{latitude:.3f}_{longitude:.3f}",
            latitude=latitude,
            longitude=longitude,
            area_km2=grid_cell_area(self.settings.grid_cell_km),
        )

        hazards = self._hazards_for_bbox(north, south, east, west)

        return IngestionResult(
            cell=cell,
            satellites=satellites,
            weather=weather_snapshot,
            vegetation=vegetation_snapshot,
            topo=topo_snapshot,
            hazards=hazards,
        )

    def as_fusion_inputs(self, result: IngestionResult) -> FusionInputs:
        return FusionInputs(
            cell=result.cell,
            satellite=result.satellites,
            weather=result.weather,
            vegetation=result.vegetation,
            topography=result.topo,
            crowd_hazards=[h.dict() for h in result.hazards] if result.hazards else None,
        )

    def _hazards_for_bbox(
        self, north: float, south: float, east: float, west: float
    ) -> List[HazardReport]:
        hazards = []
        for hazard in hazard_store.list():
            if south <= hazard.latitude <= north and west <= hazard.longitude <= east:
                hazards.append(hazard)
        return hazards

