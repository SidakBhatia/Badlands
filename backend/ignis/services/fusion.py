from __future__ import annotations

from datetime import datetime

from ignis.models.grid import FusedCell, FusionInputs
from ignis.services.ig_index import IGIndexService
from ignis.services.verification import VerificationService


class FusionService:
    """Combine heterogeneous inputs into a fused risk assessment."""

    def __init__(
        self,
        ig_index_service: IGIndexService | None = None,
        verification_service: VerificationService | None = None,
    ) -> None:
        self.ig_index = ig_index_service or IGIndexService()
        self.verification = verification_service or VerificationService()

    def fuse(self, inputs: FusionInputs) -> FusedCell:
        filtered_satellites = self.verification.filter_observations(
            inputs.satellite, inputs.vegetation.vegetation_type
        )
        sanitized_inputs = inputs.copy(update={"satellite": filtered_satellites})

        ig_index, risk_level, guidance = self.ig_index.compute(sanitized_inputs)

        return FusedCell(
            inputs=sanitized_inputs,
            ig_index=ig_index,
            risk_level=risk_level.value,
            guidance=guidance,
            updated_at=datetime.utcnow(),
        )

