from datetime import datetime
from enum import Enum
from typing import List, Optional

from pydantic import BaseModel, Field


class RiskLevel(str, Enum):
    SAFE = "safe"
    MODERATE = "moderate"
    HIGH = "high"
    EXTREME = "extreme"


class AlertChannel(str, Enum):
    PUSH = "push"
    SMS = "sms"
    EMAIL = "email"
    RADIO = "radio"
    OFFLINE = "offline"


class Alert(BaseModel):
    id: str
    cell_id: str
    risk_level: RiskLevel
    ig_index: float = Field(..., ge=0, le=10)
    title: str
    message: str
    guidance_steps: List[str]
    evacuation_routes: Optional[List[str]] = None
    shelters: Optional[List[str]] = None
    recipients: List[str]
    channels: List[AlertChannel]
    created_at: datetime = Field(default_factory=datetime.utcnow)

