from __future__ import annotations

from datetime import datetime, timedelta
from typing import Dict, Iterable, List

from ignis.models.grid import FusedCell


class OfflineService:
    """
    Prepare downloadable offline readiness bundles for low-connectivity areas.
    """

    def build_offline_package(
        self,
        fused_cells: Iterable[FusedCell],
        horizon_hours: int = 48,
    ) -> Dict:
        expiry = datetime.utcnow() + timedelta(hours=horizon_hours)
        package_cells: List[Dict] = []

        for cell in fused_cells:
            package_cells.append(
                {
                    "cell_id": cell.inputs.cell.id,
                    "latitude": cell.inputs.cell.latitude,
                    "longitude": cell.inputs.cell.longitude,
                    "ig_index": cell.ig_index,
                    "risk_level": cell.risk_level,
                    "guidance": cell.guidance,
                    "updated_at": cell.updated_at.isoformat(),
                }
            )

        return {
            "generated_at": datetime.utcnow().isoformat(),
            "expires_at": expiry.isoformat(),
            "cells": package_cells,
            "instructions": [
                "Ignis downloaded this offline bundle for the next 48 hours.",
                "Ensure push notifications and vibration alerts remain enabled.",
                "Reconnect when possible to refresh evacuation routes and shelter availability.",
            ],
        }

