from __future__ import annotations

from datetime import datetime
from typing import List, Optional

from pydantic import BaseModel, Field

from ignis.models.alerts import Alert


class HealthResponse(BaseModel):
    status: str = "ok"
    timestamp: datetime = Field(default_factory=datetime.utcnow)


class LocationRequest(BaseModel):
    latitude: float = Field(..., ge=-90, le=90)
    longitude: float = Field(..., ge=-180, le=180)


class HazardReportRequest(BaseModel):
    reporter_type: str
    description: str
    latitude: float
    longitude: float
    confidence: float = Field(default=0.5, ge=0, le=1)


class UserRegistrationRequest(BaseModel):
    id: str
    name: str
    email: Optional[str] = None
    phone: Optional[str] = None
    home_latitude: float
    home_longitude: float
    user_type: str = Field(default="resident")
    accessibility: str = Field(default="none")
    preferred_channels: List[str] = Field(default_factory=lambda: ["push"])


class IGIndexResponse(BaseModel):
    cell_id: str
    latitude: float
    longitude: float
    ig_index: float
    risk_level: str
    guidance: str
    updated_at: datetime
    satellite_detections: int
    crowd_hazards: int
    weather: dict
    vegetation: dict
    topography: dict


class AlertResponse(BaseModel):
    alerts: List[Alert]


class OfflineBundleResponse(BaseModel):
    bundle: dict

