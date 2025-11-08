from __future__ import annotations

import logging
from datetime import datetime
from typing import Optional

import httpx

from ignis.config import get_settings
from ignis.models.grid import VegetationSnapshot

logger = logging.getLogger(__name__)


async def fetch_vegetation(
    latitude: float,
    longitude: float,
    session: Optional[httpx.AsyncClient] = None,
) -> VegetationSnapshot:
    """Placeholder for vegetation dryness and soil moisture data sources."""
    settings = get_settings()
    endpoint = settings.vegetation_api
    client = session or httpx.AsyncClient(timeout=15)
    try:
        response = await client.get(endpoint, params={"lat": latitude, "lon": longitude})
        response.raise_for_status()
        payload = response.json()
        return VegetationSnapshot(
            fuel_moisture=float(payload["fuel_moisture"]),
            soil_moisture=float(payload["soil_moisture"]),
            vegetation_type=payload.get("vegetation_type", "chaparral"),
            recorded_at=datetime.fromisoformat(payload["recorded_at"]),
            provider=payload.get("provider", "veg-service"),
        )
    except Exception as exc:  # noqa: BLE001
        logger.warning("Falling back to synthetic vegetation data: %s", exc)
        return VegetationSnapshot(
            fuel_moisture=0.22,
            soil_moisture=0.18,
            vegetation_type="dry shrubland",
            recorded_at=datetime.utcnow(),
            provider="synthetic-vegetation",
        )
    finally:
        if session is None:
            await client.aclose()

