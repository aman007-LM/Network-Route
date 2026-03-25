# app/services/node_service.py
# ---------------------------------------------------------------------------
# Business logic for node operations.
# ---------------------------------------------------------------------------

from fastapi import HTTPException

from app.models.store import Node, store
from app.InMemoryStore.schemas.node import NodeCreate, NodeResponse


def create_node(body: NodeCreate) -> NodeResponse:
    name = body.name.strip()
    if not name:
        raise HTTPException(status_code=400, detail="Name is required")
    if name in store.nodes:
        raise HTTPException(status_code=400, detail=f"Node '{name}' already exists")

    node = Node(id=store.next_node_id(), name=name)
    store.nodes[name] = node
    store.adjacency[name] = []
    return NodeResponse(id=node.id, name=node.name)


def get_all_nodes() -> list[NodeResponse]:
    return [NodeResponse(id=n.id, name=n.name) for n in store.nodes.values()]


def remove_node(node_id: int) -> None:
    node = next((n for n in store.nodes.values() if n.id == node_id), None)
    if node is None:
        raise HTTPException(status_code=404, detail="Node not found")

    name = node.name

    # Cascade-delete all edges that touch this node
    edge_ids_to_remove = [
        eid for eid, e in store.edges.items()
        if e.source == name or e.destination == name
    ]
    for eid in edge_ids_to_remove:
        e = store.edges.pop(eid)
        for side in (e.source, e.destination):
            if side in store.adjacency:
                store.adjacency[side] = [
                    (nb, lat, ei)
                    for nb, lat, ei in store.adjacency[side]
                    if ei != eid
                ]

    del store.nodes[name]
    del store.adjacency[name]
