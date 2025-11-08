from __future__ import annotations

import logging
from datetime import datetime, timedelta
from typing import List, Optional

import httpx

from ignis.config import get_settings
from ignis.models.grid import SatelliteObservation

logger = logging.getLogger(__name__)


async def fetch_hotspots(
    north: float,
    south: float,
    east: float,
    west: float,
    days: int = 3,
    session: Optional[httpx.AsyncClient] = None,
) -> List[SatelliteObservation]:
    """
    Retrieve satellite hotspots from NASA FIRMS.

    The API normally requires an auth token; this helper gracefully falls back to
    synthetic demo data when the call fails so the hackathon MVP remains usable.
    """

    settings = get_settings()
    params = {
        "north": north,
        "south": south,
        "east": east,
        "west": west,
        "days": days,
        "source": "VIIRS_NOAA20_NRT",
    }

    client = session or httpx.AsyncClient(timeout=15)
    try:
        response = await client.get(settings.nasa_firms_api, params=params)
        response.raise_for_status()
        payload = response.json()
        features = payload.get("features", [])
        observations: List[SatelliteObservation] = []
        for feature in features:
            props = feature.get("properties", {})
            geometry = feature.get("geometry", {})
            coordinates = geometry.get("coordinates", [0, 0])
            acq_date = props.get("acq_date", datetime.utcnow().date().isoformat())
            acq_time = props.get("acq_time", "0000")
            acq_time = f"{acq_time[:2]}:{acq_time[2:4]}" if len(acq_time) >= 4 else "00:00"
            observations.append(
                SatelliteObservation(
                    source=props.get("source", "VIIRS"),
                    confidence=props.get("confidence", "nominal"),
                    brightness=float(props.get("bright_ti4", 0)),
                    observed_at=datetime.fromisoformat(f"{acq_date}T{acq_time}"),
                    longitude=float(coordinates[0]),
                    latitude=float(coordinates[1]),
                )
            )
        return observations
    except Exception as exc:  # noqa: BLE001 - we want a broad fallback
        logger.warning("Falling back to synthetic NASA FIRMS data: %s", exc)
        now = datetime.utcnow()
        return [
            SatelliteObservation(
                source="VIIRS",
                confidence="high",
                brightness=340.5,
                observed_at=now - timedelta(hours=2),
                latitude=south + (north - south) * 0.6,
                longitude=west + (east - west) * 0.4,
            ),
            SatelliteObservation(
                source="MODIS",
                confidence="nominal",
                brightness=310.2,
                observed_at=now - timedelta(hours=5),
                latitude=south + (north - south) * 0.2,
                longitude=west + (east - west) * 0.7,
            ),
        ]
    finally:
        if session is None:
            await client.aclose()

