from __future__ import annotations

from typing import Iterable, List, Optional

from ignis.data.crowdsourced import HazardReport, store as hazard_store
from ignis.models.alerts import Alert
from ignis.models.grid import FusedCell
from ignis.models.user import UserProfile
from ignis.services.alerting import AlertingService
from ignis.services.fusion import FusionService
from ignis.services.ingestion import DataIngestionService
from ignis.services.offline import OfflineService
from ignis.storage.repository import repository


class IgnisCoordinator:
    """
    Top-level orchestrator that wires ingestion, fusion, alerting, and offline readiness.
    """

    def __init__(self) -> None:
        self.ingestion = DataIngestionService()
        self.fusion = FusionService()
        self.alerting = AlertingService()
        self.offline = OfflineService()
        repository.ensure_seed_users()

    async def refresh_cell(self, latitude: float, longitude: float) -> FusedCell:
        ingestion_result = await self.ingestion.gather_for_location(latitude, longitude)
        fusion_inputs = self.ingestion.as_fusion_inputs(ingestion_result)
        fused_cell = self.fusion.fuse(fusion_inputs)
        repository.save_fused_cell(fused_cell)

        alerts = self.alerting.generate_alerts(fused_cell, repository.list_users())
        # In a production system we would hand alerts to a dispatcher. For the MVP we keep them in memory.
        for alert in alerts:
            self._store_alert(alert)

        return fused_cell

    def list_cells(self) -> List[FusedCell]:
        return repository.list_fused_cells()

    def get_cell(self, cell_id: str) -> Optional[FusedCell]:
        return repository.get_fused_cell(cell_id)

    def generate_offline_bundle(self) -> dict:
        cells = repository.list_fused_cells()
        return self.offline.build_offline_package(cells)

    def register_user(self, profile: UserProfile) -> None:
        repository.register_user(profile)

    def add_hazard_report(self, hazard: HazardReport) -> None:
        hazard_store.add(hazard)

    def list_hazard_reports(self) -> Iterable[HazardReport]:
        return hazard_store.list()

    def _store_alert(self, alert: Alert) -> None:
        # Placeholder for hooking up to Redis/Kafka; for now we attach to repository.
        existing = getattr(repository, "_alerts", [])
        existing.append(alert)
        repository._alerts = existing  # type: ignore[attr-defined]

    def list_alerts(self) -> List[Alert]:
        return list(getattr(repository, "_alerts", []))

