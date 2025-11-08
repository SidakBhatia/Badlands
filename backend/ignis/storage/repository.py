from __future__ import annotations

from typing import Dict, Iterable, List, Optional

from ignis.models.grid import FusedCell
from ignis.models.user import UserProfile, UserType


class InMemoryRepository:
    """
    Lightweight in-memory store suitable for the hackathon demo.

    Later we can swap this with a persistence layer (PostgreSQL + PostGIS).
    """

    def __init__(self) -> None:
        self._cells: Dict[str, FusedCell] = {}
        self._users: Dict[str, UserProfile] = {}

    def save_fused_cell(self, fused_cell: FusedCell) -> None:
        self._cells[fused_cell.inputs.cell.id] = fused_cell

    def get_fused_cell(self, cell_id: str) -> Optional[FusedCell]:
        return self._cells.get(cell_id)

    def list_fused_cells(self) -> List[FusedCell]:
        return list(self._cells.values())

    def list_cells_for_region(self, region_prefix: str) -> List[FusedCell]:
        return [cell for cell in self._cells.values() if cell.inputs.cell.id.startswith(region_prefix)]

    def register_user(self, profile: UserProfile) -> None:
        self._users[profile.id] = profile

    def get_user(self, user_id: str) -> Optional[UserProfile]:
        return self._users.get(user_id)

    def list_users(self) -> Iterable[UserProfile]:
        return self._users.values()

    def ensure_seed_users(self) -> None:
        if self._users:
            return
        self.register_user(
            UserProfile(
                id="resident-1",
                name="Taylor",
                email="taylor@example.com",
                home_latitude=34.2,
                home_longitude=-117.2,
                preferred_channels=["push", "sms"],
            )
        )
        self.register_user(
            UserProfile(
                id="farm-1",
                name="Cedar Farm",
                user_type=UserType.FARM,
                home_latitude=34.25,
                home_longitude=-117.3,
                preferred_channels=["sms"],
            )
        )
        self.register_user(
            UserProfile(
                id="responder-1",
                name="Captain Lee",
                user_type=UserType.EMERGENCY_RESPONDER,
                home_latitude=34.18,
                home_longitude=-117.25,
                preferred_channels=["push", "email"],
            )
        )


repository = InMemoryRepository()

