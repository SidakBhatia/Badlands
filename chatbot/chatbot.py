from __future__ import annotations

import asyncio
import random
import re
from typing import Optional, Tuple

from ignis.data.crowdsourced import HazardReport
from ignis.models.user import AccessibilityNeed, UserProfile, UserType
from ignis.services.coordinator import IgnisCoordinator

from . import prompts


class IgnisChatbot:
    """
    Lightweight, on-device conversational agent for Ignis.

    It runs rules and heuristics locally so hackathon teams can demonstrate the
    human-centered guidance loop without needing heavyweight LLM infrastructure.
    """

    def __init__(
        self,
        coordinator: Optional[IgnisCoordinator] = None,
        default_location: Tuple[float, float] = (34.2, -117.2),
    ) -> None:
        self.coordinator = coordinator or IgnisCoordinator()
        self.default_location = default_location

    async def ask(
        self,
        message: str,
        location: Optional[Tuple[float, float]] = None,
        user: Optional[UserProfile] = None,
    ) -> str:
        location = location or self.default_location
        user = user or UserProfile(
            id="chat-user",
            name="Chat User",
            home_latitude=location[0],
            home_longitude=location[1],
            user_type=UserType.RESIDENT,
            accessibility=AccessibilityNeed.NONE,
            preferred_channels=["push"],
        )

        text = message.lower()
        if "hazard" in text or "report" in text:
            return self._handle_hazard_reporting(message, location)
        if "offline" in text or "download" in text:
            bundle = self.coordinator.generate_offline_bundle()
            return self._format_offline_bundle(bundle)
        if "register" in text or "signup" in text:
            self.coordinator.register_user(user)
            return (
                "You're now part of the Ignis readiness network. "
                "You'll receive adaptive alerts based on your location and accessibility needs."
            )

        fused_cell = await self.coordinator.refresh_cell(*location)
        return self._format_risk_response(fused_cell)

    def _handle_hazard_reporting(
        self, message: str, location: Tuple[float, float]
    ) -> str:
        description = message.strip()
        reporter_type = "resident"
        match = re.search(r"(smoke|spark|power line|campfire)", message, re.IGNORECASE)
        if match:
            reporter_type = match.group(0)

        hazard = HazardReport(
            id=f"chat_{random.randint(1000,9999)}",
            reporter_type=reporter_type,
            description=description,
            latitude=location[0],
            longitude=location[1],
            confidence=0.6,
        )
        self.coordinator.add_hazard_report(hazard)
        return (
            "Thanks for flagging that. Ignis cross-checks citizen reports with satellite passes "
            "to accelerate detection. We'll notify nearby teams if the signal persists."
        )

    def _format_risk_response(self, fused_cell) -> str:
        guidance_lines = [fused_cell.guidance] + prompts.DEFAULT_TIPS
        satellite_count = len(fused_cell.inputs.satellite)
        crowd_count = len(fused_cell.inputs.crowd_hazards or [])
        weather = fused_cell.inputs.weather

        response = [
            f"IG Index for your area is **{fused_cell.ig_index} ({fused_cell.risk_level.upper()})**.",
            f"Satellite detections: {satellite_count} | Crowd reports: {crowd_count}",
            f"Weather snapshot: {weather.temperature_c:.1f}°C, humidity {weather.humidity:.0f}%, "
            f"wind {weather.wind_speed_kph:.0f} km/h from {weather.wind_direction_deg:.0f}°.",
            "Next steps:",
        ]
        response.extend(f"- {line}" for line in guidance_lines)
        response.append("")
        response.extend(follow_up for follow_up in prompts.FOLLOW_UP_QUESTIONS)
        return "\n".join(response)

    def _format_offline_bundle(self, bundle: dict) -> str:
        lines = [
            "Offline readiness package prepared:",
            f"- Covers {len(bundle.get('cells', []))} nearby cells",
            f"- Valid until {bundle['expires_at']}",
            "Steps:",
        ]
        lines.extend(f"  • {step}" for step in bundle.get("instructions", []))
        return "\n".join(lines)


async def demo() -> None:
    bot = IgnisChatbot()
    print(prompts.SYSTEM_PROMPT)
    print("---")
    sample_questions = [
        "What's the fire risk near me right now?",
        "Report a hazard: I smell campfire smoke near the canyon.",
        "Download offline readiness info.",
    ]
    for question in sample_questions:
        print(f"User: {question}")
        answer = await bot.ask(question)
        print(f"Ignis: {answer}\n")


if __name__ == "__main__":
    asyncio.run(demo())

