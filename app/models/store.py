# app/models/store.py
# ---------------------------------------------------------------------------
# In-memory data store — single source of truth for all mutable state.
# Replace with a database session in a real application.
# ---------------------------------------------------------------------------

from datetime import datetime


class Node:
    def __init__(self, id: int, name: str):
        self.id = id
        self.name = name


class Edge:
    def __init__(self, id: int, source: str, destination: str, latency: float):
        self.id = id
        self.source = source
        self.destination = destination
        self.latency = latency


class RouteRecord:
    def __init__(
        self,
        id: int,
        source: str,
        destination: str,
        total_latency: float,
        path: list[str],
        created_at: datetime,
    ):
        self.id = id
        self.source = source
        self.destination = destination
        self.total_latency = total_latency
        self.path = path
        self.created_at = created_at


class InMemoryStore:
    """Holds all runtime state for nodes, edges, adjacency list, and history."""

    def __init__(self):
        self.nodes: dict[str, Node] = {}                         # name -> Node
        self.edges: dict[int, Edge] = {}                         # id   -> Edge
        self.route_history: list[RouteRecord] = []

        # adjacency list: name -> [(neighbor_name, latency, edge_id)]
        self.adjacency: dict[str, list[tuple[str, float, int]]] = {}

        self._node_counter = 0
        self._edge_counter = 0
        self._route_counter = 0

    # ── counters ──────────────────────────────────────────────────────────────

    def next_node_id(self) -> int:
        self._node_counter += 1
        return self._node_counter

    def next_edge_id(self) -> int:
        self._edge_counter += 1
        return self._edge_counter

    def next_route_id(self) -> int:
        self._route_counter += 1
        return self._route_counter


# Single shared instance — import this everywhere
store = InMemoryStore()
