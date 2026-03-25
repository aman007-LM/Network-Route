# app/services/edge_service.py
# ---------------------------------------------------------------------------
# Business logic for edge operations.
# ---------------------------------------------------------------------------

from fastapi import HTTPException

from app.models.store import Edge, store
from app.InMemoryStore.schemas.edge import EdgeCreate, EdgeResponse


def create_edge(body: EdgeCreate) -> EdgeResponse:
    src, dst = body.source.strip(), body.destination.strip()

    if not src or not dst:
        raise HTTPException(status_code=400, detail="Source and destination are required")
    if src not in store.nodes:
        raise HTTPException(status_code=400, detail=f"Source node '{src}' not found")
    if dst not in store.nodes:
        raise HTTPException(status_code=400, detail=f"Destination node '{dst}' not found")

    # Duplicate check (undirected)
    for e in store.edges.values():
        if {e.source, e.destination} == {src, dst}:
            raise HTTPException(status_code=400, detail="Edge already exists between these nodes")

    edge = Edge(id=store.next_edge_id(), source=src, destination=dst, latency=body.latency)
    store.edges[edge.id] = edge

    # Undirected: add both directions to adjacency list
    store.adjacency[src].append((dst, body.latency, edge.id))
    store.adjacency[dst].append((src, body.latency, edge.id))

    return EdgeResponse(id=edge.id, source=src, destination=dst, latency=body.latency)


def get_all_edges() -> list[EdgeResponse]:
    return [
        EdgeResponse(id=e.id, source=e.source, destination=e.destination, latency=e.latency)
        for e in store.edges.values()
    ]


def remove_edge(edge_id: int) -> None:
    if edge_id not in store.edges:
        raise HTTPException(status_code=404, detail="Edge not found")

    e = store.edges.pop(edge_id)
    for side in (e.source, e.destination):
        store.adjacency[side] = [
            (nb, lat, ei)
            for nb, lat, ei in store.adjacency[side]
            if ei != edge_id
        ]
