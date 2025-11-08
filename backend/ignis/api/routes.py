from __future__ import annotations

from fastapi import APIRouter, HTTPException, status

from ignis.api.schemas import (
    AlertResponse,
    HazardReportRequest,
    HealthResponse,
    IGIndexResponse,
    LocationRequest,
    OfflineBundleResponse,
    UserRegistrationRequest,
)
from ignis.data.crowdsourced import HazardReport
from ignis.models.user import AccessibilityNeed, UserProfile, UserType
from ignis.services.coordinator import IgnisCoordinator

router = APIRouter(prefix="/api", tags=["ignis"])
coordinator = IgnisCoordinator()


@router.get("/status", response_model=HealthResponse)
async def status() -> HealthResponse:
    return HealthResponse()


@router.post("/refresh", response_model=IGIndexResponse)
async def refresh_cell(request: LocationRequest) -> IGIndexResponse:
    fused_cell = await coordinator.refresh_cell(request.latitude, request.longitude)
    return IGIndexResponse(
        cell_id=fused_cell.inputs.cell.id,
        latitude=fused_cell.inputs.cell.latitude,
        longitude=fused_cell.inputs.cell.longitude,
        ig_index=fused_cell.ig_index,
        risk_level=fused_cell.risk_level,
        guidance=fused_cell.guidance,
        updated_at=fused_cell.updated_at,
        satellite_detections=len(fused_cell.inputs.satellite),
        crowd_hazards=len(fused_cell.inputs.crowd_hazards or []),
        weather=fused_cell.inputs.weather.dict(),
        vegetation=fused_cell.inputs.vegetation.dict(),
        topography=fused_cell.inputs.topography.dict(),
    )


@router.get("/cells", response_model=list[IGIndexResponse])
async def list_cells() -> list[IGIndexResponse]:
    cells = coordinator.list_cells()
    return [
        IGIndexResponse(
            cell_id=cell.inputs.cell.id,
            latitude=cell.inputs.cell.latitude,
            longitude=cell.inputs.cell.longitude,
            ig_index=cell.ig_index,
            risk_level=cell.risk_level,
            guidance=cell.guidance,
            updated_at=cell.updated_at,
            satellite_detections=len(cell.inputs.satellite),
            crowd_hazards=len(cell.inputs.crowd_hazards or []),
            weather=cell.inputs.weather.dict(),
            vegetation=cell.inputs.vegetation.dict(),
            topography=cell.inputs.topography.dict(),
        )
        for cell in cells
    ]


@router.get("/alerts", response_model=AlertResponse)
async def list_alerts() -> AlertResponse:
    return AlertResponse(alerts=coordinator.list_alerts())


@router.post(
    "/hazards",
    status_code=status.HTTP_201_CREATED,
)
async def submit_hazard(request: HazardReportRequest) -> dict:
    hazard = HazardReport(
        id=f"{request.latitude}_{request.longitude}_{request.reporter_type}",
        reporter_type=request.reporter_type,
        description=request.description,
        latitude=request.latitude,
        longitude=request.longitude,
        confidence=request.confidence,
    )
    coordinator.add_hazard_report(hazard)
    return {"status": "accepted"}


@router.post(
    "/users",
    status_code=status.HTTP_201_CREATED,
)
async def register_user(request: UserRegistrationRequest) -> dict:
    try:
        user_type = UserType(request.user_type)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    try:
        accessibility = AccessibilityNeed(request.accessibility)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc

    profile = UserProfile(
        id=request.id,
        name=request.name,
        email=request.email,
        phone=request.phone,
        home_latitude=request.home_latitude,
        home_longitude=request.home_longitude,
        user_type=user_type,
        accessibility=accessibility,
        preferred_channels=request.preferred_channels,
    )
    coordinator.register_user(profile)
    return {"status": "registered"}


@router.get("/offline-bundle", response_model=OfflineBundleResponse)
async def offline_bundle() -> OfflineBundleResponse:
    bundle = coordinator.generate_offline_bundle()
    return OfflineBundleResponse(bundle=bundle)

