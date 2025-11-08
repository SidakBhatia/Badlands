from __future__ import annotations

from datetime import datetime
from typing import Dict, List

from pydantic import BaseModel, Field


class HazardReport(BaseModel):
    id: str
    reporter_type: str
    description: str
    latitude: float
    longitude: float
    reported_at: datetime = Field(default_factory=datetime.utcnow)
    confidence: float = Field(
        default=0.5, description="Crowd-sourced confidence in the report (0-1)."
    )


class CrowdHazardStore:
    """
    In-memory hazard store for hackathon demo.

    A real deployment would stream reports into durable storage (Redis, PostgreSQL,
    or a messaging system).
    """

    def __init__(self) -> None:
        self._hazards: Dict[str, HazardReport] = {}

    def add(self, hazard: HazardReport) -> None:
        self._hazards[hazard.id] = hazard

    def list(self) -> List[HazardReport]:
        return list(self._hazards.values())


store = CrowdHazardStore()

