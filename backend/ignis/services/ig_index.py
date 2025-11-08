from __future__ import annotations

from typing import Tuple

from ignis.models.alerts import RiskLevel
from ignis.models.grid import FusionInputs


class IGIndexService:
    """
    Compute the Ignition Index (IG Index) on a 0–10 scale.

    The formula blends satellite heat intensity with weather, vegetation dryness,
    topography, and crowd hazard presence. The implementation is intentionally
    transparent and explainable for community trust.
    """

    def compute(self, inputs: FusionInputs) -> Tuple[float, RiskLevel, str]:
        satellite_score = self._satellite_score(inputs)
        weather_score = self._weather_score(inputs)
        vegetation_score = self._vegetation_score(inputs)
        topography_score = self._topography_score(inputs)
        hazard_bonus = 1.0 if inputs.crowd_hazards else 0.0

        raw = (
            satellite_score * 0.4
            + weather_score * 0.25
            + vegetation_score * 0.2
            + topography_score * 0.1
            + hazard_bonus * 0.05
        )

        ig_index = max(0.0, min(10.0, round(raw, 1)))
        risk_level = self._risk_from_index(ig_index)
        guidance = self._guidance_for_level(risk_level)
        return ig_index, risk_level, guidance

    def _satellite_score(self, inputs: FusionInputs) -> float:
        if not inputs.satellite:
            return 2.5  # background risk even without detections
        avg_brightness = sum(obs.brightness for obs in inputs.satellite) / len(
            inputs.satellite
        )
        confidence_factor = sum(
            1.0 if obs.confidence.lower() == "high" else 0.6 for obs in inputs.satellite
        ) / len(inputs.satellite)
        return min(10.0, (avg_brightness / 50.0) * confidence_factor)

    def _weather_score(self, inputs: FusionInputs) -> float:
        weather = inputs.weather
        humidity_component = max(0.0, (30 - weather.humidity) / 3)
        wind_component = min(10.0, weather.wind_speed_kph / 4)
        temperature_component = max(0.0, (weather.temperature_c - 20) / 2)
        return min(10.0, humidity_component * 0.5 + wind_component * 0.3 + temperature_component * 0.2)

    def _vegetation_score(self, inputs: FusionInputs) -> float:
        veg = inputs.vegetation
        dryness = (1 - veg.fuel_moisture) * 7
        soil = (1 - veg.soil_moisture) * 3
        return min(10.0, dryness + soil)

    def _topography_score(self, inputs: FusionInputs) -> float:
        topo = inputs.topography
        slope_factor = min(10.0, topo.slope_deg / 2)
        elevation_factor = min(10.0, topo.elevation_m / 400)
        return (slope_factor * 0.7) + (elevation_factor * 0.3)

    def _risk_from_index(self, index: float) -> RiskLevel:
        if index <= 3:
            return RiskLevel.SAFE
        if index <= 6:
            return RiskLevel.MODERATE
        if index <= 8:
            return RiskLevel.HIGH
        return RiskLevel.EXTREME

    def _guidance_for_level(self, level: RiskLevel) -> str:
        guidance_map = {
            RiskLevel.SAFE: "Conditions are calm. Review evacuation kits and stay informed.",
            RiskLevel.MODERATE: "Keep defensible space clear and watch for local advisories.",
            RiskLevel.HIGH: "Prepare to evacuate; move valuables indoors and check neighbors.",
            RiskLevel.EXTREME: "Ignition likely. Execute evacuation plans and follow official routes.",
        }
        return guidance_map[level]

