from __future__ import annotations

import json
import os
import sqlite3
import uuid
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from fastapi import Depends, Header, HTTPException

BASE_DIR = Path(__file__).resolve().parent.parent
DEFAULT_DB = BASE_DIR / "data" / "company_hub.db"
CONTEXT_FILE = BASE_DIR / "data" / "company_context.json"


def utc_now() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def new_id(prefix: str) -> str:
    return f"{prefix}-{uuid.uuid4().hex[:8]}"


def get_db_path() -> Path:
    path = Path(os.getenv("DB_PATH", str(DEFAULT_DB)))
    path.parent.mkdir(parents=True, exist_ok=True)
    return path


def connect() -> sqlite3.Connection:
    conn = sqlite3.connect(get_db_path())
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


def initialize_db() -> None:
    with connect() as conn:
        conn.executescript("""
        CREATE TABLE IF NOT EXISTS context_snapshots (
            id TEXT PRIMARY KEY,
            created_at TEXT NOT NULL,
            created_by TEXT NOT NULL,
            source TEXT NOT NULL,
            content_json TEXT NOT NULL,
            status TEXT NOT NULL DEFAULT 'proposed',
            approvers_json TEXT NOT NULL DEFAULT '[]',
            approved_at TEXT
        );
        CREATE TABLE IF NOT EXISTS memory_entries (
            id TEXT PRIMARY KEY,
            created_at TEXT NOT NULL,
            created_by TEXT NOT NULL,
            source TEXT NOT NULL,
            category TEXT NOT NULL,
            content TEXT NOT NULL,
            status TEXT NOT NULL,
            approved_by TEXT,
            approved_at TEXT,
            supersedes_id TEXT
        );
        CREATE TABLE IF NOT EXISTS decisions (
            id TEXT PRIMARY KEY,
            created_at TEXT NOT NULL,
            proposed_by TEXT NOT NULL,
            title TEXT NOT NULL,
            options_json TEXT NOT NULL,
            recommendation TEXT NOT NULL,
            rationale TEXT NOT NULL,
            status TEXT NOT NULL,
            approved_by TEXT,
            approved_at TEXT,
            approvals_json TEXT NOT NULL DEFAULT '[]',
            required_approvals INTEGER NOT NULL DEFAULT 2,
            requires_unanimity INTEGER NOT NULL DEFAULT 0
        );
        CREATE TABLE IF NOT EXISTS tasks (
            id TEXT PRIMARY KEY,
            created_at TEXT NOT NULL,
            updated_at TEXT NOT NULL,
            created_by TEXT NOT NULL,
            assigned_to TEXT,
            title TEXT NOT NULL,
            description TEXT NOT NULL,
            area TEXT NOT NULL,
            status TEXT NOT NULL,
            due_date TEXT,
            source TEXT NOT NULL
        );
        CREATE TABLE IF NOT EXISTS events (
            id TEXT PRIMARY KEY,
            created_at TEXT NOT NULL,
            actor TEXT NOT NULL,
            event_type TEXT NOT NULL,
            entity_type TEXT NOT NULL,
            entity_id TEXT NOT NULL,
            summary TEXT NOT NULL,
            metadata_json TEXT NOT NULL
        );
        CREATE INDEX IF NOT EXISTS idx_memory_status ON memory_entries(status, created_at);
        CREATE INDEX IF NOT EXISTS idx_decisions_status ON decisions(status, created_at);
        CREATE INDEX IF NOT EXISTS idx_tasks_status ON tasks(status, updated_at);
        CREATE INDEX IF NOT EXISTS idx_events_created ON events(created_at);
        """)
        # Small forward-compatible migration for local databases created by earlier builds.
        context_columns = {row["name"] for row in conn.execute("PRAGMA table_info(context_snapshots)").fetchall()}
        if "status" not in context_columns:
            conn.execute("ALTER TABLE context_snapshots ADD COLUMN status TEXT NOT NULL DEFAULT 'proposed'")
        if "approvers_json" not in context_columns:
            conn.execute("ALTER TABLE context_snapshots ADD COLUMN approvers_json TEXT NOT NULL DEFAULT '[]'")
        if "approved_at" not in context_columns:
            conn.execute("ALTER TABLE context_snapshots ADD COLUMN approved_at TEXT")
        decision_columns = {row["name"] for row in conn.execute("PRAGMA table_info(decisions)").fetchall()}
        if "approvals_json" not in decision_columns:
            conn.execute("ALTER TABLE decisions ADD COLUMN approvals_json TEXT NOT NULL DEFAULT '[]'")
        if "required_approvals" not in decision_columns:
            conn.execute("ALTER TABLE decisions ADD COLUMN required_approvals INTEGER NOT NULL DEFAULT 2")
        if "requires_unanimity" not in decision_columns:
            conn.execute("ALTER TABLE decisions ADD COLUMN requires_unanimity INTEGER NOT NULL DEFAULT 0")
        existing = conn.execute("SELECT COUNT(*) AS n FROM context_snapshots").fetchone()["n"]
        if not existing:
            with CONTEXT_FILE.open("r", encoding="utf-8") as handle:
                context = json.load(handle)
            conn.execute(
                "INSERT INTO context_snapshots (id, created_at, created_by, source, content_json, status, approvers_json) VALUES (?, ?, ?, ?, ?, 'proposed', '[]')",
                ("CTX-BASE", utc_now(), "Founders (initial draft)", "Founder-supplied project concept; unvalidated hypotheses clearly marked", json.dumps(context)),
            )
            add_event(conn, "System", "context.seeded", "context", "CTX-BASE", "Initial company context seeded from project setup", {"status": "draft context"})


def add_event(
    conn: sqlite3.Connection,
    actor: str,
    event_type: str,
    entity_type: str,
    entity_id: str,
    summary: str,
    metadata: dict[str, Any] | None = None,
) -> None:
    conn.execute(
        "INSERT INTO events (id, created_at, actor, event_type, entity_type, entity_id, summary, metadata_json) VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
        (new_id("EVT"), utc_now(), actor, event_type, entity_type, entity_id, summary, json.dumps(metadata or {})),
    )


def row_to_dict(row: sqlite3.Row) -> dict[str, Any]:
    return dict(row)


def decode_json_field(item: dict[str, Any], field: str, new_field: str | None = None) -> dict[str, Any]:
    new_field = new_field or field.removesuffix("_json")
    if field in item:
        try:
            item[new_field] = json.loads(item.pop(field))
        except (TypeError, json.JSONDecodeError):
            item[new_field] = [] if field.endswith("_json") else None
    return item


def parse_tokens() -> dict[str, str]:
    raw = os.getenv("HUB_TOKENS", "").strip()
    if raw:
        try:
            parsed = json.loads(raw)
            if isinstance(parsed, dict):
                return {str(k): str(v) for k, v in parsed.items()}
        except json.JSONDecodeError as exc:
            raise RuntimeError("HUB_TOKENS must be a JSON object mapping bearer tokens to founder labels") from exc
    if os.getenv("APP_ENV", "development").lower() == "production":
        return {}
    return {
        "founder1-demo-token": "Founder 1",
        "founder2-demo-token": "Founder 2",
        "founder3-demo-token": "Founder 3",
    }


def authenticate(authorization: str | None = Header(default=None)) -> str:
    if not authorization or not authorization.lower().startswith("bearer "):
        raise HTTPException(status_code=401, detail="Provide a founder token in the Authorization: Bearer header")
    token = authorization.split(" ", 1)[1].strip()
    tokens = parse_tokens()
    if not tokens:
        raise HTTPException(status_code=503, detail="Company Hub authentication is not configured. Set HUB_TOKENS before production use.")
    actor = tokens.get(token)
    if not actor:
        raise HTTPException(status_code=401, detail="Invalid founder token")
    return actor


def get_context(conn: sqlite3.Connection) -> dict[str, Any]:
    row = conn.execute("SELECT * FROM context_snapshots ORDER BY created_at DESC LIMIT 1").fetchone()
    if not row:
        return {}
    context = json.loads(row["content_json"])
    try:
        approvers = json.loads(row["approvers_json"] or "[]")
    except (KeyError, TypeError, json.JSONDecodeError):
        approvers = []
    status = row["status"] if "status" in row.keys() else "proposed"
    context["context_provenance"] = {
        "id": row["id"],
        "created_at": row["created_at"],
        "created_by": row["created_by"],
        "source": row["source"],
        "status": status,
        "approvers": approvers,
        "approved_at": row["approved_at"] if "approved_at" in row.keys() else None,
    }
    return context


def list_memory(conn: sqlite3.Connection, approved_only: bool = False) -> list[dict[str, Any]]:
    if approved_only:
        rows = conn.execute("SELECT * FROM memory_entries WHERE status='approved' ORDER BY created_at DESC").fetchall()
    else:
        rows = conn.execute("SELECT * FROM memory_entries ORDER BY created_at DESC").fetchall()
    return [row_to_dict(row) for row in rows]


def list_decisions(conn: sqlite3.Connection, approved_only: bool = False) -> list[dict[str, Any]]:
    if approved_only:
        rows = conn.execute("SELECT * FROM decisions WHERE status='approved' ORDER BY created_at DESC").fetchall()
    else:
        rows = conn.execute("SELECT * FROM decisions ORDER BY created_at DESC").fetchall()
    result = []
    for row in rows:
        item = row_to_dict(row)
        decode_json_field(item, "options_json", "options")
        decode_json_field(item, "approvals_json", "approvals")
        result.append(item)
    return result


def list_tasks(conn: sqlite3.Connection) -> list[dict[str, Any]]:
    return [row_to_dict(row) for row in conn.execute("SELECT * FROM tasks ORDER BY CASE status WHEN 'doing' THEN 0 WHEN 'todo' THEN 1 WHEN 'blocked' THEN 2 ELSE 3 END, updated_at DESC").fetchall()]


def list_events(conn: sqlite3.Connection, limit: int = 50) -> list[dict[str, Any]]:
    rows = conn.execute("SELECT * FROM events ORDER BY created_at DESC LIMIT ?", (max(1, min(200, limit)),)).fetchall()
    result = []
    for row in rows:
        item = row_to_dict(row)
        decode_json_field(item, "metadata_json", "metadata")
        result.append(item)
    return result


def knowledge_agent(conn: sqlite3.Connection, question: str) -> dict[str, Any]:
    context = get_context(conn)
    approved_memory = list_memory(conn, approved_only=True)
    approved_decisions = list_decisions(conn, approved_only=True)
    q = question.lower()
    sections: list[dict[str, Any]] = []

    def add_section(label: str, value: Any, source: str) -> None:
        if value not in (None, "", [], {}):
            sections.append({"section": label, "content": value, "source": source})

    # Lightweight retrieval: return relevant approved context sections, not an invented answer.
    context_is_approved = context.get("context_provenance", {}).get("status") == "approved"
    if context_is_approved and any(word in q for word in ["customer", "user", "target", "market"]):
        add_section("customer", context.get("customer"), "CTX-BASE: approved initial context; hypotheses are unvalidated")
    if context_is_approved and any(word in q for word in ["product", "recipe", "ingredient", "diet", "allerg", "mvp"]):
        add_section("product", context.get("product"), "CTX-BASE: approved initial context; product scope draft")
    if context_is_approved and any(word in q for word in ["business", "price", "revenue", "model", "finance"]):
        add_section("business_model", context.get("business_model"), "CTX-BASE: assumptions, not validated")
    if context_is_approved and any(word in q for word in ["architecture", "hub", "agent", "api", "memory"]):
        add_section("architecture", context.get("architecture"), "CTX-BASE: architecture draft")
    if context_is_approved and any(word in q for word in ["policy", "allergy", "safety", "privacy"]):
        add_section("policies", context.get("policies"), "CTX-BASE: initial policy draft")
    for entry in approved_memory:
        searchable = f"{entry['category']} {entry['content']} {entry['source']}".lower()
        query_terms = [term for term in re_split_words(q) if len(term) > 3]
        if query_terms and any(term in searchable for term in query_terms):
            sections.append({"section": "approved_memory", "content": entry["content"], "source": entry["source"], "memory_id": entry["id"], "approved_by": entry["approved_by"], "approved_at": entry["approved_at"]})
    for decision in approved_decisions:
        searchable = f"{decision['title']} {decision['recommendation']} {decision['rationale']}".lower()
        if any(term in searchable for term in [t for t in re_split_words(q) if len(t) > 3]):
            sections.append({"section": "approved_decision", "content": decision["title"], "recommendation": decision["recommendation"], "rationale": decision["rationale"], "decision_id": decision["id"], "approved_by": decision["approved_by"]})
    return {
        "agent": "Knowledge Agent",
        "question": question,
        "answer": ("Here is the approved company information relevant to your question. Hypotheses remain labeled and should not be presented as customer-validated facts." if context_is_approved else "The base company context is still awaiting founder approval. I am not treating draft context as approved company facts. Approve the context snapshot with two founders, then ask again."),
        "context_status": context.get("context_provenance", {}).get("status", "unknown"),
        "retrieved_sections": sections,
        "approved_memory_count": len(approved_memory),
        "approved_decision_count": len(approved_decisions),
    }


def re_split_words(value: str) -> list[str]:
    import re
    return re.findall(r"[a-z0-9]+", value.lower())


def operations_agent(conn: sqlite3.Connection, actor: str, task_type: str, payload: dict[str, Any]) -> dict[str, Any]:
    if task_type == "standup_summary":
        tasks = list_tasks(conn)
        counts: dict[str, int] = {key: 0 for key in ["todo", "doing", "blocked", "done"]}
        for task in tasks:
            counts[task["status"]] = counts.get(task["status"], 0) + 1
        blockers = [task for task in tasks if task["status"] == "blocked"]
        unassigned = [task for task in tasks if not task["assigned_to"] and task["status"] != "done"]
        return {"agent": "Operations Agent", "task_type": task_type, "counts": counts, "blockers": blockers, "unassigned_tasks": unassigned, "next_step": "Assign each unassigned task and agree on an owner for every blocker."}

    if task_type == "create_followup_tasks":
        action_items = payload.get("action_items", [])
        if not isinstance(action_items, list) or not action_items:
            raise HTTPException(status_code=400, detail="action_items must be a non-empty array")
        created = []
        for item in action_items:
            if not isinstance(item, dict) or not item.get("title"):
                continue
            task_id = new_id("TASK")
            now = utc_now()
            assigned_to = item.get("assigned_to")
            title = str(item["title"]).strip()[:160]
            description = str(item.get("description", ""))[:2000]
            area = str(item.get("area", "operations"))[:80]
            source = str(payload.get("source", "Operations Agent action-item handoff"))[:500]
            conn.execute(
                "INSERT INTO tasks (id, created_at, updated_at, created_by, assigned_to, title, description, area, status, due_date, source) VALUES (?, ?, ?, ?, ?, ?, ?, ?, 'todo', ?, ?)",
                (task_id, now, now, f"Operations Agent (requested by {actor})", assigned_to, title, description, area, item.get("due_date"), source),
            )
            add_event(conn, f"Operations Agent (requested by {actor})", "task.created", "task", task_id, f"Created follow-up task: {title}", {"assigned_to": assigned_to, "area": area, "source": source})
            created.append({"id": task_id, "title": title, "assigned_to": assigned_to, "area": area, "status": "todo"})
        if not created:
            raise HTTPException(status_code=400, detail="No valid action items were supplied")
        return {"agent": "Operations Agent", "task_type": task_type, "created_tasks": created, "handoff_note": "Tasks are visible to all founders. Assignees should acknowledge and update status."}

    if task_type == "weekly_report":
        decisions = list_decisions(conn, approved_only=True)
        tasks = list_tasks(conn)
        events = list_events(conn, limit=100)
        return {
            "agent": "Operations Agent",
            "task_type": task_type,
            "report_draft": {
                "generated_at": utc_now(),
                "completed_tasks": [task for task in tasks if task["status"] == "done"],
                "active_tasks": [task for task in tasks if task["status"] in ["todo", "doing", "blocked"]],
                "approved_decisions": decisions,
                "recent_events": events[:20],
                "founder_review_required": True,
                "note": "This is a draft generated from hub records. Founders must add meeting discussion, customer evidence and outcomes before approving it as the weekly report.",
            },
        }

    if task_type == "customer_insight_handoff":
        insight = str(payload.get("insight", "")).strip()
        if len(insight) < 10:
            raise HTTPException(status_code=400, detail="Provide a specific customer insight of at least 10 characters")
        source = str(payload.get("source", "Customer conversation; add date and participant reference"))[:500]
        memory_id = new_id("MEM")
        conn.execute(
            "INSERT INTO memory_entries (id, created_at, created_by, source, category, content, status) VALUES (?, ?, ?, ?, ?, ?, 'proposed')",
            (memory_id, utc_now(), actor, source, "customer_insight", insight),
        )
        add_event(conn, actor, "memory.proposed", "memory", memory_id, "Customer insight submitted for founder approval", {"source": source, "category": "customer_insight"})
        task_id = new_id("TASK")
        now = utc_now()
        title = "Assess product requirement from customer insight"
        conn.execute(
            "INSERT INTO tasks (id, created_at, updated_at, created_by, assigned_to, title, description, area, status, due_date, source) VALUES (?, ?, ?, ?, ?, ?, ?, 'product', 'todo', NULL, ?)",
            (task_id, now, now, "Operations Agent", payload.get("assigned_to"), title, f"Review proposed insight {memory_id}: {insight}", f"Derived from proposed memory {memory_id}"),
        )
        add_event(conn, "Operations Agent", "task.created", "task", task_id, title, {"depends_on_memory_proposal": memory_id})
        return {"agent": "Operations Agent", "task_type": task_type, "memory_proposal_id": memory_id, "task_id": task_id, "status": "proposal_pending; task_created", "next_step": "A founder other than the proposer should review the source and approve or reject the memory proposal. The product owner then reviews the task."}

    raise HTTPException(status_code=400, detail="Unsupported task_type. Use standup_summary, create_followup_tasks, weekly_report or customer_insight_handoff.")
