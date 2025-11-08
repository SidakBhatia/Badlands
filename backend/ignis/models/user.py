from enum import Enum
from typing import List, Optional

from pydantic import BaseModel, Field


class UserType(str, Enum):
    RESIDENT = "resident"
    FARM = "farm"
    HIKER = "hiker"
    EMERGENCY_RESPONDER = "emergency_responder"
    TRAVELER = "traveler"


class AccessibilityNeed(str, Enum):
    LIMITED_MOBILITY = "limited_mobility"
    HEARING_IMPAIRED = "hearing_impaired"
    VISION_IMPAIRED = "vision_impaired"
    NONE = "none"


class UserProfile(BaseModel):
    id: str
    name: str
    email: Optional[str] = None
    phone: Optional[str] = None
    home_latitude: float
    home_longitude: float
    user_type: UserType = Field(default=UserType.RESIDENT)
    accessibility: AccessibilityNeed = Field(default=AccessibilityNeed.NONE)
    preferred_channels: List[str] = Field(default_factory=lambda: ["push"])

