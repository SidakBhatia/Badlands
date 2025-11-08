from __future__ import annotations

import logging
from datetime import datetime
from typing import Optional

import httpx

from ignis.config import get_settings
from ignis.models.grid import WeatherSnapshot

logger = logging.getLogger(__name__)


async def fetch_weather(
    latitude: float,
    longitude: float,
    session: Optional[httpx.AsyncClient] = None,
) -> WeatherSnapshot:
    params = {
        "latitude": latitude,
        "longitude": longitude,
        "hourly": "temperature_2m,relativehumidity_2m,precipitation,windspeed_10m,winddirection_10m",
        "forecast_days": 1,
    }
    settings = get_settings()
    client = session or httpx.AsyncClient(timeout=15)
    try:
        response = await client.get(settings.weather_api, params=params)
        response.raise_for_status()
        payload = response.json()
        data = payload["hourly"]
        # pick most recent entry
        timestamp = data["time"][0]
        return WeatherSnapshot(
            temperature_c=float(data["temperature_2m"][0]),
            humidity=float(data["relativehumidity_2m"][0]),
            wind_speed_kph=float(data["windspeed_10m"][0]),
            wind_direction_deg=float(data["winddirection_10m"][0]),
            precipitation_mm=float(data["precipitation"][0]),
            recorded_at=datetime.fromisoformat(timestamp),
            provider="open-meteo",
        )
    except Exception as exc:  # noqa: BLE001
        logger.warning("Falling back to synthetic weather data: %s", exc)
        return WeatherSnapshot(
            temperature_c=32.0,
            humidity=18.0,
            wind_speed_kph=22.0,
            wind_direction_deg=210.0,
            precipitation_mm=0.0,
            recorded_at=datetime.utcnow(),
            provider="synthetic-weather",
        )
    finally:
        if session is None:
            await client.aclose()

