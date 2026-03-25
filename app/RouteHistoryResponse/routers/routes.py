# app/routers/routes.py
# ---------------------------------------------------------------------------
# Router (controller) for /routes endpoints.
# ---------------------------------------------------------------------------

from datetime import datetime
from typing import Optional

from fastapi import APIRouter, Query

from app.validator.route import RouteHistoryResponse, RouteRequest, RouteResponse
from app.RouteHistoryResponse.services import route_service

router = APIRouter(prefix="/routes", tags=["Routes"])


@router.post("/shortest", response_model=RouteResponse)
def get_shortest_route(body: RouteRequest):
    return route_service.find_shortest_route(body)


@router.get("/history", response_model=list[RouteHistoryResponse])
def get_route_history(
    source: Optional[str] = Query(None),
    destination: Optional[str] = Query(None),
    limit: Optional[int] = Query(None, ge=1),
    date_from: Optional[datetime] = Query(None),
    date_to: Optional[datetime] = Query(None),
):
    return route_service.get_route_history(source, destination, limit, date_from, date_to)
