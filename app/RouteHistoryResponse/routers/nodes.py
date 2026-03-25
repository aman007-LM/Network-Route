# app/routers/nodes.py
# ---------------------------------------------------------------------------
# Router (controller) for /nodes endpoints.
# Handles HTTP concerns only — delegates all logic to node_service.
# ---------------------------------------------------------------------------

from fastapi import APIRouter

from app.InMemoryStore.schemas.node import NodeCreate, NodeResponse
from app.RouteHistoryResponse.services import node_service

router = APIRouter(prefix="/nodes", tags=["Nodes"])


@router.post("", response_model=NodeResponse, status_code=201)
def add_node(body: NodeCreate):
    return node_service.create_node(body)


@router.get("", response_model=list[NodeResponse])
def list_nodes():
    return node_service.get_all_nodes()


@router.delete("/{node_id}", status_code=204)
def delete_node(node_id: int):
    node_service.remove_node(node_id)
