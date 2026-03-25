# app/services/route_service.py
# ---------------------------------------------------------------------------
# Business logic for shortest-path queries and route history.
# ---------------------------------------------------------------------------

import heapq
from datetime import datetime
from typing import Optional

from fastapi import HTTPException

from app.models.store import RouteRecord, store
from app.validator.route import RouteHistoryResponse, RouteRequest, RouteResponse


# ── Dijkstra ──────────────────────────────────────────────────────────────────

def _dijkstra(source: str, destination: str) -> tuple[float, list[str]] | None:
    """
    Returns (total_latency, path) if a path exists, otherwise None.
    Uses a min-heap for O((V + E) log V) complexity.
    """
    dist: dict[str, float] = {source: 0.0}
    prev: dict[str, Optional[str]] = {source: None}
    heap: list[tuple[float, str]] = [(0.0, source)]

    while heap:
        cost, node = heapq.heappop(heap)

        if node == destination:
            path: list[str] = []
            cur: Optional[str] = destination
            while cur is not None:
                path.append(cur)
                cur = prev.get(cur)
            path.reverse()
            return cost, path

        if cost > dist.get(node, float("inf")):
            continue  # stale entry — skip

        for neighbor, latency, _ in store.adjacency.get(node, []):
            new_cost = cost + latency
            if new_cost < dist.get(neighbor, float("inf")):
                dist[neighbor] = new_cost
                prev[neighbor] = node
                heapq.heappush(heap, (new_cost, neighbor))

    return None  # no path found


# ── Public service functions ───────────────────────────────────────────────────

def find_shortest_route(body: RouteRequest) -> RouteResponse:
    src, dst = body.source.strip(), body.destination.strip()

    if src not in store.nodes:
        raise HTTPException(status_code=400, detail=f"Source node '{src}' not found")
    if dst not in store.nodes:
        raise HTTPException(status_code=400, detail=f"Destination node '{dst}' not found")

    result = _dijkstra(src, dst)
    if result is None:
        raise HTTPException(
            status_code=404,
            detail=f"No path exists between {src} and {dst}",
        )

    total_latency, path = result

    # Persist to history
    record = RouteRecord(
        id=store.next_route_id(),
        source=src,
        destination=dst,
        total_latency=total_latency,
        path=path,
        created_at=datetime.utcnow(),
    )
    store.route_history.append(record)

    return RouteResponse(total_latency=total_latency, path=path)


def get_route_history(
    source: Optional[str],
    destination: Optional[str],
    limit: Optional[int],
    date_from: Optional[datetime],
    date_to: Optional[datetime],
) -> list[RouteHistoryResponse]:
    results = store.route_history[:]

    if source:
        results = [r for r in results if r.source == source]
    if destination:
        results = [r for r in results if r.destination == destination]
    if date_from:
        results = [r for r in results if r.created_at >= date_from]
    if date_to:
        results = [r for r in results if r.created_at <= date_to]
    if limit:
        results = results[:limit]

    return [
        RouteHistoryResponse(
            id=r.id,
            source=r.source,
            destination=r.destination,
            total_latency=r.total_latency,
            path=r.path,
            created_at=r.created_at,
        )
        for r in results
    ]
