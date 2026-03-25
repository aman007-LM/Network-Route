# app/routers/edges.py
# ---------------------------------------------------------------------------
# Router (controller) for /edges endpoints.
# ---------------------------------------------------------------------------

from fastapi import APIRouter

from app.InMemoryStore.schemas.edge import EdgeCreate, EdgeResponse
from app.RouteHistoryResponse.services import edge_service

router = APIRouter(prefix="/edges", tags=["Edges"])


@router.post("", response_model=EdgeResponse, status_code=201)
def add_edge(body: EdgeCreate):
    return edge_service.create_edge(body)


@router.get("", response_model=list[EdgeResponse])
def list_edges():
    return edge_service.get_all_edges()


@router.delete("/{edge_id}", status_code=204)
def delete_edge(edge_id: int):
    edge_service.remove_edge(edge_id)
