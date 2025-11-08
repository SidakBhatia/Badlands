from __future__ import annotations

from typing import List

from ignis.models.grid import SatelliteObservation


class VerificationService:
    """
    Lightweight AI-inspired heuristic layer to reduce false positives.

    A production version would use a trained classifier; here we rely on interpret-able
    heuristics so the hackathon demo can still reason about the results.
    """

    def filter_observations(
        self,
        observations: List[SatelliteObservation],
        vegetation_type: str,
        historical_signature: float = 0.5,
    ) -> List[SatelliteObservation]:
        filtered = []
        for obs in observations:
            persistence_bonus = 0.2 if self._is_persistent(obs) else -0.1
            veg_factor = 1.0 if "forest" in vegetation_type.lower() else 0.8
            signature_factor = 1.0 if historical_signature < 0.4 else 0.7

            score = (obs.brightness / 350.0) + persistence_bonus
            score *= veg_factor * signature_factor

            if score >= 0.4 and obs.confidence.lower() != "low":
                filtered.append(obs)
        return filtered

    def _is_persistent(self, observation: SatelliteObservation) -> bool:
        # Without historical timeseries we approximate persistence with brightness.
        return observation.brightness > 320

