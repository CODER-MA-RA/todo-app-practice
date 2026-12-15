import json
import logging
import time

from fastapi import FastAPI, HTTPException, Request, Response
from prometheus_client import CONTENT_TYPE_LATEST, Counter, Histogram, generate_latest
from pydantic import BaseModel

STUDENT = "Mousa Rami Naim Abdallah - 20222022467 & Mohammad Rami Naim - 20222022468" 

# ---------- Logging: one JSON object per line ----------
class JsonFormatter(logging.Formatter):
    def format(self, record):
        log = {
            "time": self.formatTime(record, "%Y-%m-%dT%H:%M:%S"),
            "level": record.levelname,
            "service": "todo-api",
            "student": STUDENT,
            "message": record.getMessage(),
        }
        return json.dumps(log)


handler = logging.StreamHandler()
handler.setFormatter(JsonFormatter())
logger = logging.getLogger("todo-api")
logger.addHandler(handler)
logger.setLevel(logging.INFO)

# ---------- Metrics for Prometheus ----------
REQUEST_COUNT = Counter(
    "http_requests_total", "Total HTTP requests", ["method", "path", "status"]
)
REQUEST_TIME = Histogram(
    "http_request_duration_seconds", "Request duration in seconds", ["path"]
)

app = FastAPI(title=f"To-Do API - {STUDENT}")


@app.middleware("http")
async def measure(request: Request, call_next):
    start = time.time()
    response = await call_next(request)
    duration = time.time() - start
    # use the route template (/todos/{todo_id}) instead of the real URL (/todos/17)
    route = request.scope.get("route")
    path = route.path if route else request.url.path
    if path != "/metrics":
        REQUEST_COUNT.labels(request.method, path, response.status_code).inc()
        REQUEST_TIME.labels(path).observe(duration)
    return response


# ---------- Data (kept in memory) ----------
class TodoIn(BaseModel):
    title: str


todos = {}
next_id = 1


@app.get("/health")
def health():
    return {"status": "ok"}


@app.get("/todos")
def list_todos():
    logger.info(f"Listing {len(todos)} todos")
    return list(todos.values())


@app.post("/todos", status_code=201)
def create_todo(item: TodoIn):
    global next_id
    if not item.title.strip():
        logger.warning("Rejected a todo with an empty title")
        raise HTTPException(status_code=400, detail="Title cannot be empty")
    todo = {"id": next_id, "title": item.title, "done": False}
    todos[next_id] = todo
    next_id += 1
    logger.info(f"Created todo {todo['id']}")
    return todo


@app.delete("/todos/{todo_id}")
def delete_todo(todo_id: int):
    if todo_id not in todos:
        logger.error(f"Todo {todo_id} not found")
        raise HTTPException(status_code=404, detail="Todo not found")
    del todos[todo_id]
    logger.info(f"Deleted todo {todo_id}")
    return {"deleted": todo_id}


@app.get("/metrics")
def metrics():
    return Response(generate_latest(), media_type=CONTENT_TYPE_LATEST)
