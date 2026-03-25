# 🌐 Network Route Optimization API

A FastAPI application for managing network nodes and edges, and querying the shortest latency path between any two nodes using **Dijkstra's algorithm**.

---

## 📁 Project Structure

```
route_optimizer/
├── main.py                        # Entry point — registers all routers
├── requirements.txt
└── app/
    ├── models/
    │   └── store.py               # Data classes + shared in-memory store
    ├── schemas/
    │   ├── node.py                # NodeCreate, NodeResponse
    │   ├── edge.py                # EdgeCreate, EdgeResponse
    │   └── route.py               # RouteRequest, RouteResponse, RouteHistoryResponse
    ├── services/
    │   ├── node_service.py        # Node business logic
    │   ├── edge_service.py        # Edge business logic
    │   └── route_service.py       # Dijkstra algorithm + history filtering
    └── routers/
        ├── nodes.py               # /nodes endpoints
        ├── edges.py               # /edges endpoints
        └── routes.py              # /routes endpoints
```

---

## ⚙️ Setup & Installation

### 1. Clone the repository

```bash
git clone https://github.com/your-username/route-optimizer.git
cd route-optimizer
```

### 2. Create and activate a virtual environment

```bash
python -m venv venv

# macOS / Linux
source venv/bin/activate

# Windows
venv\Scripts\activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Run the server

```bash
uvicorn main:app --reload
```

The API will be available at `http://localhost:8000`.  
Interactive docs (Swagger UI) are at `http://localhost:8000/docs`.

---

## 📡 API Reference

### Nodes

#### ➕ Add Node
```
POST /nodes
```
**Request Body:**
```json
{ "name": "ServerA" }
```
**Response `201`:**
```json
{ "id": 1, "name": "ServerA" }
```
**Errors:** `400` — name missing or already exists

---

#### 📋 List All Nodes
```
GET /nodes
```
**Response `200`:**
```json
[
  { "id": 1, "name": "ServerA" },
  { "id": 2, "name": "ServerB" }
]
```

---

#### 🗑️ Delete Node
```
DELETE /nodes/{node_id}
```
> ⚠️ Deleting a node also removes all edges connected to it.

**Response:** `204 No Content`  
**Errors:** `404` — node not found

---

### Edges

#### ➕ Add Edge
```
POST /edges
```
**Request Body:**
```json
{
  "source": "ServerA",
  "destination": "ServerB",
  "latency": 12.5
}
```
**Response `201`:**
```json
{
  "id": 1,
  "source": "ServerA",
  "destination": "ServerB",
  "latency": 12.5
}
```
**Errors:** `400` — source/destination missing or not found, latency ≤ 0, duplicate edge

---

#### 📋 List All Edges
```
GET /edges
```
**Response `200`:**
```json
[
  { "id": 1, "source": "ServerA", "destination": "ServerB", "latency": 12.5 }
]
```

---

#### 🗑️ Delete Edge
```
DELETE /edges/{edge_id}
```
**Response:** `204 No Content`  
**Errors:** `404` — edge not found

---

### Routes

#### 🔍 Get Shortest Route
```
POST /routes/shortest
```
**Request Body:**
```json
{ "source": "ServerA", "destination": "ServerD" }
```
**Response `200` (path found):**
```json
{
  "total_latency": 23.4,
  "path": ["ServerA", "ServerB", "ServerD"]
}
```
**Response `404` (no path):**
```json
{ "detail": "No path exists between ServerA and ServerD" }
```
**Errors:** `400` — invalid or non-existent nodes

---

#### 📜 Get Route Query History
```
GET /routes/history
```
**Query Parameters (all optional):**

| Parameter    | Type     | Description                        |
|--------------|----------|------------------------------------|
| `source`     | `string` | Filter by source node name         |
| `destination`| `string` | Filter by destination node name    |
| `limit`      | `int`    | Max number of records to return    |
| `date_from`  | `datetime` | Filter records on or after date  |
| `date_to`    | `datetime` | Filter records on or before date |

**Example:**
```
GET /routes/history?source=ServerA&limit=5
```

**Response `200`:**
```json
[
  {
    "id": 1,
    "source": "ServerA",
    "destination": "ServerD",
    "total_latency": 23.4,
    "path": ["ServerA", "ServerB", "ServerD"],
    "created_at": "2026-02-20T14:32:00Z"
  }
]
```

---

## 🧪 Example Workflow

```bash
# 1. Add nodes
curl -X POST http://localhost:8000/nodes -H "Content-Type: application/json" -d '{"name": "ServerA"}'
curl -X POST http://localhost:8000/nodes -H "Content-Type: application/json" -d '{"name": "ServerB"}'
curl -X POST http://localhost:8000/nodes -H "Content-Type: application/json" -d '{"name": "ServerC"}'
curl -X POST http://localhost:8000/nodes -H "Content-Type: application/json" -d '{"name": "ServerD"}'

# 2. Add edges
curl -X POST http://localhost:8000/edges -H "Content-Type: application/json" \
  -d '{"source": "ServerA", "destination": "ServerB", "latency": 10}'
curl -X POST http://localhost:8000/edges -H "Content-Type: application/json" \
  -d '{"source": "ServerB", "destination": "ServerD", "latency": 13.4}'
curl -X POST http://localhost:8000/edges -H "Content-Type: application/json" \
  -d '{"source": "ServerA", "destination": "ServerC", "latency": 5}'
curl -X POST http://localhost:8000/edges -H "Content-Type: application/json" \
  -d '{"source": "ServerC", "destination": "ServerD", "latency": 50}'

# 3. Find shortest path (A → D via B, total latency = 23.4)
curl -X POST http://localhost:8000/routes/shortest -H "Content-Type: application/json" \
  -d '{"source": "ServerA", "destination": "ServerD"}'

# 4. View history
curl http://localhost:8000/routes/history
```

---

## 🏗️ Architecture

| Layer       | Location           | Responsibility                                       |
|-------------|--------------------|------------------------------------------------------|
| **Router**  | `app/routers/`     | HTTP handling only — parse request, return response  |
| **Service** | `app/services/`    | All business logic, validation, algorithm            |
| **Schema**  | `app/schemas/`     | Pydantic request/response models and input validation|
| **Model**   | `app/models/`      | Data structures and shared in-memory store           |

> Routers never access the store directly — they only call services.  
> This keeps logic testable and makes swapping to a database straightforward.

---

## 🔬 Algorithm

Shortest path is computed using **Dijkstra's algorithm** with a min-heap (`heapq`).

- The graph is treated as **undirected** — an edge A → B is also traversable as B → A.
- Time complexity: **O((V + E) log V)** where V = nodes, E = edges.
- Every successful route query is automatically saved to history.

---

## 🛠️ Tech Stack

| Tool       | Purpose                         |
|------------|---------------------------------|
| FastAPI    | Web framework                   |
| Pydantic   | Data validation & serialization |
| Uvicorn    | ASGI server                     |
| heapq      | Min-heap for Dijkstra           |

---

## 📝 Notes

- **Storage is in-memory** — all data is lost on server restart. To add persistence, replace `InMemoryStore` in `app/models/store.py` with a SQLAlchemy/SQLModel session.
- Edges are **undirected** by default. To make them directed, remove the reverse adjacency entry in `edge_service.py`.
- The interactive Swagger UI at `/docs` lets you test all endpoints without any extra tooling.
