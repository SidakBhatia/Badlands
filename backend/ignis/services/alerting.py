from __future__ import annotations

import uuid
from typing import Iterable, List

from ignis.models.alerts import Alert, AlertChannel, RiskLevel
from ignis.models.grid import FusedCell
from ignis.models.user import AccessibilityNeed, UserProfile, UserType
from ignis.utils.geo import haversine_distance_km


class AlertingService:
    """
    Generate adaptive alerts tailored to user profiles and predicted fire spread.
    """

    def __init__(self) -> None:
        self._shelters = [
            "Bear Creek Community Center",
            "Highland High School Gym",
            "North Valley Fairgrounds",
        ]
        self._routes = [
            "CA-38 East toward Redlands",
            "Mountain View Rd → Highway 330 South",
        ]

    def generate_alerts(
        self,
        fused_cell: FusedCell,
        users: Iterable[UserProfile],
    ) -> List[Alert]:
        alerts: List[Alert] = []
        risk_level = RiskLevel(fused_cell.risk_level)

        if risk_level == RiskLevel.SAFE:
            return alerts

        for user in users:
            distance = haversine_distance_km(
                fused_cell.inputs.cell.latitude,
                fused_cell.inputs.cell.longitude,
                user.home_latitude,
                user.home_longitude,
            )

            if distance > 80 and risk_level != RiskLevel.EXTREME:
                continue  # avoid alert fatigue for distant, moderate risk

            channels = self._preferred_channels(user)
            guidance_steps = self._personalized_guidance(risk_level, user)

            alerts.append(
                Alert(
                    id=str(uuid.uuid4()),
                    cell_id=fused_cell.inputs.cell.id,
                    risk_level=risk_level,
                    ig_index=fused_cell.ig_index,
                    title=self._alert_title(risk_level),
                    message=self._alert_message(risk_level, distance),
                    guidance_steps=guidance_steps,
                    evacuation_routes=self._routes if risk_level in {RiskLevel.HIGH, RiskLevel.EXTREME} else None,
                    shelters=self._shelters if risk_level in {RiskLevel.HIGH, RiskLevel.EXTREME} else None,
                    recipients=[user.id],
                    channels=channels,
                )
            )
        return alerts

    def _preferred_channels(self, user: UserProfile) -> List[AlertChannel]:
        channels = []
        for channel in user.preferred_channels:
            try:
                channels.append(AlertChannel(channel))
            except ValueError:
                continue
        if not channels:
            channels.append(AlertChannel.PUSH)
        if user.accessibility == AccessibilityNeed.HEARING_IMPAIRED:
            channels.append(AlertChannel.PUSH)
        if user.accessibility == AccessibilityNeed.LIMITED_MOBILITY:
            channels.append(AlertChannel.SMS)
        return list(dict.fromkeys(channels))  # dedupe preserving order

    def _alert_title(self, risk_level: RiskLevel) -> str:
        titles = {
            RiskLevel.MODERATE: "Increased Fire Potential",
            RiskLevel.HIGH: "High Wildfire Readiness Needed",
            RiskLevel.EXTREME: "Extreme Ignition Risk - Prepare Now",
        }
        return titles[risk_level]

    def _alert_message(self, risk_level: RiskLevel, distance: float) -> str:
        base = {
            RiskLevel.MODERATE: "Stay alert. Dry fuels and wind could spark fires nearby.",
            RiskLevel.HIGH: "Conditions are prime for fire spread. Begin home hardening steps.",
            RiskLevel.EXTREME: "Ignition likely in your area. Prepare to evacuate immediately.",
        }[risk_level]
        return f"{base} Estimated distance to hotspot: {distance:.1f} km."

    def _personalized_guidance(
        self, risk_level: RiskLevel, user: UserProfile
    ) -> List[str]:
        guidance = [
            "Check the Ignis app for live IG Index updates.",
            "Coordinate with neighbors and share readiness plans.",
        ]
        if risk_level == RiskLevel.MODERATE:
            guidance.extend(
                [
                    "Remove dry debris within 10 meters of structures.",
                    "Review local fire ban updates.",
                ]
            )
        elif risk_level == RiskLevel.HIGH:
            guidance.extend(
                [
                    "Shut windows, vents, and eaves to block embers.",
                    "Stage go-bags and place essential documents in vehicles.",
                ]
            )
        else:  # EXTREME
            guidance.extend(
                [
                    "Evacuate pets and livestock to preplanned safe zones.",
                    "Help vulnerable neighbors reach transportation.",
                ]
            )

        if user.user_type == UserType.FARM:
            guidance.append("Irrigate defensible perimeters around crops if safe.")
        if user.user_type == UserType.EMERGENCY_RESPONDER:
            guidance.append("Activate local volunteer network for situational checks.")
        if user.accessibility == AccessibilityNeed.LIMITED_MOBILITY:
            guidance.append("Request assistance for evacuation loading through Ignis hotline.")
        if user.accessibility == AccessibilityNeed.VISION_IMPAIRED:
            guidance.append("Enable audible alert mode in settings.")

        return guidance

