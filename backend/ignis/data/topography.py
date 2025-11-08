from __future__ import annotations

import logging
from typing import Optional

from ignis.models.grid import TopographySnapshot

logger = logging.getLogger(__name__)


async def fetch_topography(
    latitude: float,
    longitude: float,
    dataset_path: Optional[str] = None,
) -> TopographySnapshot:
    """
    Retrieve topographic context for a grid cell.

    In the hackathon timeframe we rely on a deterministic synthetic model, but the
    function is structured so raster queries or USGS APIs can be plugged in later.
    """
    # TODO: Integrate with real DEM tiles (SRTM, Copernicus) post-hackathon.
    elevation = 650.0 + (latitude % 1) * 150
    slope = 12.5 + (longitude % 1) * 3
    aspect = (latitude * longitude) % 360
    if dataset_path:
        logger.info("Topography dataset override provided: %s", dataset_path)
    return TopographySnapshot(
        elevation_m=elevation,
        slope_deg=slope,
        aspect_deg=aspect,
        source=dataset_path or "synthetic-topography",
    )

