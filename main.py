# main.py
# ---------------------------------------------------------------------------
# Application entry point — registers all routers and starts the app.
# ---------------------------------------------------------------------------

from fastapi import FastAPI

from app.RouteHistoryResponse.routers import edges, nodes, routes

app = FastAPI(
    title="Network Route Optimization API",
    version="2.0.0",
    description="Manage network nodes/edges and query shortest latency paths.",
)

app.include_router(nodes.router)
app.include_router(edges.router)
app.include_router(routes.router)
