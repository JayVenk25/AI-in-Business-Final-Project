from __future__ import annotations

import json
import os
from contextlib import asynccontextmanager
from pathlib import Path
from typing import Any

from fastapi import Depends, FastAPI, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from dotenv import load_dotenv

load_dotenv()
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

from app.hub import (
    add_event,
    authenticate,
    connect,
    get_context,
    initialize_db,
    knowledge_agent,
    list_decisions,
    list_events,
    list_memory,
    list_tasks,
    new_id,
    operations_agent,
    utc_now,
)
from app.recipes import recommend_recipes

BASE_DIR = Path(__file__).resolve().parent.parent
STATIC_DIR = Path(__file__).resolve().parent / "static"


@asynccontextmanager
async def lifespan(app: FastAPI):
    initialize_db()
    yield


app = FastAPI(
    title="Pantry Recipe Finder + Company AI Hub",
    description=(
        "A student-company MVP: ingredient-first recipe matching with dietary filters, plus a shared company hub API "
        "for approved context, provenance-aware memory, decisions, agents and task handoffs."
    ),
    version="0.1.0",
    lifespan=lifespan,
)
app.add_middleware(
    CORSMiddleware,
    allow_origins=os.getenv("CORS_ORIGINS", "*").split(","),
    allow_credentials=False,
    allow_methods=["GET", "POST", "PATCH", "OPTIONS"],
    allow_headers=["Authorization", "Content-Type"],
)
app.mount("/static", StaticFiles(directory=STATIC_DIR), name="static")


class RecipeRequest(BaseModel):
    ingredients: list[str] | str = Field(..., description="Ingredient names, either a list or comma-separated string")
    dietary_preferences: list[str] = Field(default_factory=list)
    avoid_ingredients: list[str] | str = Field(default_factory=list)
    allergens_to_avoid: list[str] = Field(default_factory=list)
    servings: int = Field(default=2, ge=1, le=12)
    limit: int = Field(default=5, ge=1, le=10)


class MemoryProposal(BaseModel):
    category: str = Field(..., min_length=2, max_length=80)
    content: str = Field(..., min_length=5, max_length=3000)
    source: str = Field(..., min_length=3, max_length=500)
    supersedes_id: str | None = None


class DecisionProposal(BaseModel):
    title: str = Field(..., min_length=4, max_length=200)
    options: list[str] = Field(..., min_length=2, max_length=10)
    recommendation: str = Field(..., min_length=2, max_length=500)
    rationale: str = Field(..., min_length=5, max_length=3000)
    requires_unanimity: bool = False


class TaskCreate(BaseModel):
    title: str = Field(..., min_length=3, max_length=160)
    description: str = Field(default="", max_length=2000)
    area: str = Field(default="operations", max_length=80)
    assigned_to: str | None = Field(default=None, max_length=100)
    due_date: str | None = Field(default=None, max_length=40)
    source: str = Field(default="Founder-created task", max_length=500)


class TaskUpdate(BaseModel):
    status: str | None = None
    assigned_to: str | None = None
    description: str | None = Field(default=None, max_length=2000)


class AgentRun(BaseModel):
    question: str | None = None
    task_type: str | None = None
    payload: dict[str, Any] = Field(default_factory=dict)


class EventCreate(BaseModel):
    event_type: str = Field(..., min_length=3, max_length=80)
    entity_type: str = Field(default="company", max_length=80)
    entity_id: str = Field(default="general", max_length=100)
    summary: str = Field(..., min_length=3, max_length=500)
    metadata: dict[str, Any] = Field(default_factory=dict)


@app.get("/", include_in_schema=False)
def home():
    return FileResponse(STATIC_DIR / "index.html")


@app.get("/hub", include_in_schema=False)
def hub_page():
    return FileResponse(STATIC_DIR / "hub.html")


@app.get("/health")
def health():
    return {"status": "ok", "service": "Pantry Recipe Finder + Company AI Hub", "time": utc_now()}


@app.get("/api/recipes/catalog")
def recipe_catalog():
    # Public catalogue metadata only. The recommendation endpoint applies all selected filters.
    from app.recipes import RECIPES
    return {"count": len(RECIPES), "recipes": [{"id": r["id"], "title": r["title"], "diets": r["diets"], "allergens": r["allergens"]} for r in RECIPES]}


@app.post("/api/recipes/recommend")
def recipes(request: RecipeRequest):
    return recommend_recipes(
        ingredients=request.ingredients,
        dietary_preferences=request.dietary_preferences,
        avoid_ingredients=request.avoid_ingredients,
        allergens_to_avoid=request.allergens_to_avoid,
        servings=request.servings,
        limit=request.limit,
    )


# ----------------------------- Company AI Hub -----------------------------


@app.get("/api/hub/context")
def hub_context(actor: str = Depends(authenticate)):
    with connect() as conn:
        return {
            "actor": actor,
            "context": get_context(conn),
            "approved_memory": list_memory(conn, approved_only=True),
            "approved_decisions": list_decisions(conn, approved_only=True),
        }


@app.post("/api/hub/context/approve")
def approve_context(actor: str = Depends(authenticate)):
    with connect() as conn:
        row = conn.execute("SELECT * FROM context_snapshots ORDER BY created_at DESC LIMIT 1").fetchone()
        if not row:
            raise HTTPException(status_code=404, detail="Context snapshot not found")
        status = row["status"] if "status" in row.keys() else "proposed"
        try:
            approvers = json.loads(row["approvers_json"] or "[]") if "approvers_json" in row.keys() else []
        except (TypeError, json.JSONDecodeError):
            approvers = []
        if status == "approved":
            return {"id": row["id"], "status": "approved", "approvers": approvers, "approvals_required": 2, "message": "Context is already approved."}
        if actor not in approvers:
            approvers.append(actor)
        new_status = "approved" if len(approvers) >= 2 else "proposed"
        approved_at = utc_now() if new_status == "approved" else None
        conn.execute("UPDATE context_snapshots SET status=?, approvers_json=?, approved_at=? WHERE id=?", (new_status, json.dumps(approvers), approved_at, row["id"]))
        add_event(conn, actor, "context.approval_recorded", "context", row["id"], f"Recorded founder approval for context snapshot ({len(approvers)}/2)", {"approvers": approvers, "status": new_status})
    return {"id": row["id"], "status": new_status, "approvers": approvers, "approvals_required": 2, "message": "Context is approved." if new_status == "approved" else "One more distinct founder must confirm this context snapshot."}


@app.get("/api/hub/memory")
def hub_memory(status: str | None = Query(default=None), actor: str = Depends(authenticate)):
    with connect() as conn:
        items = list_memory(conn, approved_only=False)
    if status:
        items = [item for item in items if item["status"] == status]
    return {"actor": actor, "items": items}


@app.post("/api/hub/memory/proposals")
def propose_memory(request: MemoryProposal, actor: str = Depends(authenticate)):
    memory_id = new_id("MEM")
    with connect() as conn:
        conn.execute(
            "INSERT INTO memory_entries (id, created_at, created_by, source, category, content, status, supersedes_id) VALUES (?, ?, ?, ?, ?, ?, 'proposed', ?)",
            (memory_id, utc_now(), actor, request.source, request.category, request.content, request.supersedes_id),
        )
        add_event(conn, actor, "memory.proposed", "memory", memory_id, f"Proposed memory update: {request.category}", {"source": request.source, "supersedes_id": request.supersedes_id})
    return {"id": memory_id, "status": "proposed", "message": "A founder must review and approve this entry before agents treat it as company memory."}


@app.post("/api/hub/memory/{memory_id}/approve")
def approve_memory(memory_id: str, actor: str = Depends(authenticate)):
    with connect() as conn:
        row = conn.execute("SELECT * FROM memory_entries WHERE id=?", (memory_id,)).fetchone()
        if not row:
            raise HTTPException(status_code=404, detail="Memory proposal not found")
        if row["status"] != "proposed":
            raise HTTPException(status_code=409, detail=f"Memory entry is already {row['status']}")
        if row["created_by"] == actor:
            raise HTTPException(status_code=403, detail="A different founder must approve a memory proposal")
        conn.execute("UPDATE memory_entries SET status='approved', approved_by=?, approved_at=? WHERE id=?", (actor, utc_now(), memory_id))
        add_event(conn, actor, "memory.approved", "memory", memory_id, "Approved proposed company memory", {"proposed_by": row["created_by"], "source": row["source"]})
    return {"id": memory_id, "status": "approved", "approved_by": actor}


@app.post("/api/hub/memory/{memory_id}/reject")
def reject_memory(memory_id: str, actor: str = Depends(authenticate)):
    with connect() as conn:
        row = conn.execute("SELECT * FROM memory_entries WHERE id=?", (memory_id,)).fetchone()
        if not row:
            raise HTTPException(status_code=404, detail="Memory proposal not found")
        if row["status"] != "proposed":
            raise HTTPException(status_code=409, detail=f"Memory entry is already {row['status']}")
        conn.execute("UPDATE memory_entries SET status='rejected', approved_by=?, approved_at=? WHERE id=?", (actor, utc_now(), memory_id))
        add_event(conn, actor, "memory.rejected", "memory", memory_id, "Rejected proposed company memory", {"proposed_by": row["created_by"]})
    return {"id": memory_id, "status": "rejected", "reviewed_by": actor}


@app.get("/api/hub/decisions")
def hub_decisions(status: str | None = Query(default=None), actor: str = Depends(authenticate)):
    with connect() as conn:
        items = list_decisions(conn, approved_only=False)
    if status:
        items = [item for item in items if item["status"] == status]
    return {"actor": actor, "items": items}


@app.post("/api/hub/decisions/proposals")
def propose_decision(request: DecisionProposal, actor: str = Depends(authenticate)):
    decision_id = new_id("DEC")
    with connect() as conn:
        conn.execute(
            "INSERT INTO decisions (id, created_at, proposed_by, title, options_json, recommendation, rationale, status, approvals_json, required_approvals, requires_unanimity) VALUES (?, ?, ?, ?, ?, ?, ?, 'proposed', '[]', ?, ?)",
            (decision_id, utc_now(), actor, request.title, json.dumps(request.options), request.recommendation, request.rationale, 3 if request.requires_unanimity else 2, 1 if request.requires_unanimity else 0),
        )
        add_event(conn, actor, "decision.proposed", "decision", decision_id, f"Proposed decision: {request.title}", {"options": request.options, "recommendation": request.recommendation})
    return {"id": decision_id, "status": "proposed", "message": "This recommendation is not an approved company decision yet."}


@app.post("/api/hub/decisions/{decision_id}/approve")
def approve_decision(decision_id: str, actor: str = Depends(authenticate)):
    with connect() as conn:
        row = conn.execute("SELECT * FROM decisions WHERE id=?", (decision_id,)).fetchone()
        if not row:
            raise HTTPException(status_code=404, detail="Decision proposal not found")
        if row["status"] == "approved":
            try:
                current_approvals = json.loads(row["approvals_json"] or "[]")
            except (TypeError, json.JSONDecodeError):
                current_approvals = []
            return {"id": decision_id, "status": "approved", "approvals": current_approvals, "approvals_required": row["required_approvals"]}
        try:
            approvals = json.loads(row["approvals_json"] or "[]")
        except (TypeError, json.JSONDecodeError):
            approvals = []
        if actor not in approvals:
            approvals.append(actor)
        required = int(row["required_approvals"] or 2)
        approved = len(approvals) >= required
        status = "approved" if approved else "proposed"
        approved_at = utc_now() if approved else None
        approved_by = ", ".join(approvals) if approved else None
        conn.execute("UPDATE decisions SET status=?, approvals_json=?, approved_by=?, approved_at=? WHERE id=?", (status, json.dumps(approvals), approved_by, approved_at, decision_id))
        add_event(conn, actor, "decision.approval_recorded", "decision", decision_id, f"Recorded decision vote ({len(approvals)}/{required}): {row['title']}", {"approvals": approvals, "required_approvals": required, "proposed_by": row["proposed_by"]})
    return {"id": decision_id, "status": status, "approvals": approvals, "approvals_required": required, "message": "Decision approved." if approved else f"{required - len(approvals)} more founder approval(s) required."}


@app.get("/api/hub/tasks")
def hub_tasks(status: str | None = Query(default=None), assigned_to: str | None = Query(default=None), actor: str = Depends(authenticate)):
    with connect() as conn:
        items = list_tasks(conn)
    if status:
        items = [item for item in items if item["status"] == status]
    if assigned_to:
        items = [item for item in items if item["assigned_to"] == assigned_to]
    return {"actor": actor, "items": items}


@app.post("/api/hub/tasks")
def create_task(request: TaskCreate, actor: str = Depends(authenticate)):
    task_id = new_id("TASK")
    now = utc_now()
    with connect() as conn:
        conn.execute(
            "INSERT INTO tasks (id, created_at, updated_at, created_by, assigned_to, title, description, area, status, due_date, source) VALUES (?, ?, ?, ?, ?, ?, ?, ?, 'todo', ?, ?)",
            (task_id, now, now, actor, request.assigned_to, request.title, request.description, request.area, request.due_date, request.source),
        )
        add_event(conn, actor, "task.created", "task", task_id, f"Created task: {request.title}", {"assigned_to": request.assigned_to, "area": request.area, "source": request.source})
    return {"id": task_id, "status": "todo", "created_by": actor}


@app.patch("/api/hub/tasks/{task_id}")
def update_task(task_id: str, request: TaskUpdate, actor: str = Depends(authenticate)):
    allowed_statuses = {"todo", "doing", "blocked", "done"}
    with connect() as conn:
        row = conn.execute("SELECT * FROM tasks WHERE id=?", (task_id,)).fetchone()
        if not row:
            raise HTTPException(status_code=404, detail="Task not found")
        status = request.status if request.status is not None else row["status"]
        if status not in allowed_statuses:
            raise HTTPException(status_code=400, detail="status must be todo, doing, blocked or done")
        assigned_to = request.assigned_to if request.assigned_to is not None else row["assigned_to"]
        description = request.description if request.description is not None else row["description"]
        conn.execute("UPDATE tasks SET status=?, assigned_to=?, description=?, updated_at=? WHERE id=?", (status, assigned_to, description, utc_now(), task_id))
        add_event(conn, actor, "task.updated", "task", task_id, f"Updated task: {row['title']}", {"status": status, "assigned_to": assigned_to})
    return {"id": task_id, "status": status, "assigned_to": assigned_to, "updated_by": actor}


@app.get("/api/hub/events")
def hub_events(limit: int = Query(default=50, ge=1, le=200), actor: str = Depends(authenticate)):
    with connect() as conn:
        return {"actor": actor, "items": list_events(conn, limit=limit)}


@app.post("/api/hub/events")
def record_event(request: EventCreate, actor: str = Depends(authenticate)):
    event_id = new_id("EVT")
    with connect() as conn:
        add_event(conn, actor, request.event_type, request.entity_type, request.entity_id, request.summary, request.metadata)
        row = conn.execute("SELECT id FROM events ORDER BY created_at DESC LIMIT 1").fetchone()
        event_id = row["id"] if row else event_id
    return {"id": event_id, "recorded_by": actor}


@app.get("/api/hub/agents")
def hub_agents(actor: str = Depends(authenticate)):
    return {
        "actor": actor,
        "agents": [
            {"name": "knowledge_agent", "label": "Knowledge Agent", "purpose": "Retrieve approved context, decisions and memory with provenance. Does not treat proposals as approved facts."},
            {"name": "operations_agent", "label": "Operations Agent", "purpose": "Summarize standups, create follow-up tasks, draft weekly reports and turn customer insights into reviewable handoffs."},
        ],
    }


@app.post("/api/hub/agents/{agent_name}/run")
def run_agent(agent_name: str, request: AgentRun, actor: str = Depends(authenticate)):
    with connect() as conn:
        if agent_name == "knowledge_agent":
            if not request.question:
                raise HTTPException(status_code=400, detail="question is required for knowledge_agent")
            result = knowledge_agent(conn, request.question)
        elif agent_name == "operations_agent":
            if not request.task_type:
                raise HTTPException(status_code=400, detail="task_type is required for operations_agent")
            result = operations_agent(conn, actor, request.task_type, request.payload)
        else:
            raise HTTPException(status_code=404, detail="Unknown agent. Use knowledge_agent or operations_agent.")
        add_event(conn, actor, "agent.invoked", "agent", agent_name, f"Invoked {agent_name}", {"question": request.question, "task_type": request.task_type})
        return {"requested_by": actor, "result": result}
