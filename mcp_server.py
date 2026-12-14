from __future__ import annotations

import json
import logging
import os
from typing import Any, Literal
from urllib.parse import quote

import httpx
import uvicorn
from dotenv import load_dotenv
from mcp.server.mcpserver import Context, MCPServer
from mcp.server.mcpserver.exceptions import ToolError
from starlette.applications import Starlette
from starlette.requests import Request
from starlette.responses import JSONResponse

load_dotenv()

# Suppress verbose httpx request logs so URLs/details stay clean.
logging.getLogger("httpx").setLevel(logging.WARNING)
logging.getLogger("httpcore").setLevel(logging.WARNING)

DEFAULT_HUB_API_URL = "https://pantry-company-mvp.onrender.com"
DEFAULT_HUB_API_TIMEOUT = 30.0

TaskStatus = Literal["todo", "doing", "blocked", "done"]
OperationsTaskType = Literal[
    "standup_summary",
    "create_followup_tasks",
    "weekly_report",
    "customer_insight_handoff",
]


def get_hub_api_url() -> str:
    """Return the configured Company AI Hub REST API base URL."""
    raw = os.getenv("HUB_API_URL", DEFAULT_HUB_API_URL).strip().rstrip("/")
    return raw or DEFAULT_HUB_API_URL


def get_hub_timeout() -> float:
    """Return the HTTP timeout (seconds) for requests to the Hub REST API."""
    raw = os.getenv("HUB_API_TIMEOUT", "").strip()
    if not raw:
        return DEFAULT_HUB_API_TIMEOUT
    try:
        value = float(raw)
        return value if value > 0 else DEFAULT_HUB_API_TIMEOUT
    except ValueError:
        return DEFAULT_HUB_API_TIMEOUT


def create_http_client(base_url: str, timeout: float = DEFAULT_HUB_API_TIMEOUT) -> httpx.AsyncClient:
    """Create the async HTTP client used to call the Company AI Hub REST API."""
    return httpx.AsyncClient(base_url=base_url, timeout=timeout)


def extract_bearer_header(ctx: Context[Any, Any]) -> str:
    """Extract and validate the Authorization: Bearer header from the MCP request.

    The MCP server never stores or validates founder tokens locally; it only
    ensures a well-formed Bearer header is present and forwards it to the Hub REST API.
    """
    headers = ctx.headers
    if not headers:
        raise ToolError("Authentication required: provide 'Authorization: Bearer <founder-token>'.")

    auth_header: str | None = None
    for key, value in headers.items():
        if key.lower() == "authorization":
            auth_header = value
            break

    if not auth_header or not auth_header.strip():
        raise ToolError("Authentication required: provide 'Authorization: Bearer <founder-token>'.")

    parts = auth_header.strip().split(" ", 1)
    if len(parts) != 2 or parts[0].lower() != "bearer" or not parts[1].strip():
        raise ToolError("Invalid Authorization header format: expected 'Authorization: Bearer <founder-token>'.")

    return f"Bearer {parts[1].strip()}"


def _extract_error_detail(response: httpx.Response) -> str:
    """Extract a safe human-readable error detail from a Hub API error response."""
    try:
        payload = response.json()
    except ValueError:
        text = response.text.strip()
        return text[:300] if text else ""

    if isinstance(payload, dict) and "detail" in payload:
        detail = payload["detail"]
        if isinstance(detail, str):
            return detail
        if isinstance(detail, list):
            parts = []
            for err in detail:
                if isinstance(err, dict):
                    loc = ".".join(str(p) for p in err.get("loc", []))
                    msg = str(err.get("msg", "validation error"))
                    parts.append(f"{loc}: {msg}" if loc else msg)
                else:
                    parts.append(str(err))
            return "; ".join(parts)
        return json.dumps(detail)

    return ""


async def call_hub_api(
    ctx: Context[Any, Any],
    method: str,
    path: str,
    *,
    params: dict[str, Any] | None = None,
    json_body: dict[str, Any] | None = None,
) -> dict[str, Any]:
    """Forward an authenticated request to the Company AI Hub REST API."""
    auth_header = extract_bearer_header(ctx)
    base_url = get_hub_api_url()
    timeout = get_hub_timeout()

    try:
        async with create_http_client(base_url, timeout=timeout) as client:
            response = await client.request(
                method,
                path,
                params=params,
                json=json_body,
                headers={"Authorization": auth_header},
            )
    except httpx.TimeoutException as exc:
        raise ToolError(
            f"Timed out connecting to the Company AI Hub API after {timeout:.0f}s."
        ) from exc
    except httpx.RequestError as exc:
        raise ToolError(
            f"Unable to reach the Company AI Hub API ({type(exc).__name__})."
        ) from exc

    if response.status_code >= 400:
        detail = _extract_error_detail(response)
        status = response.status_code
        if status == 401:
            raise ToolError(f"Authentication failed (401): {detail or 'Invalid founder token.'}")
        if status == 403:
            raise ToolError(f"Permission denied (403): {detail or 'Action not permitted for this founder.'}")
        if status == 404:
            raise ToolError(f"Not found (404): {detail or 'Requested resource was not found.'}")
        if status in (400, 422):
            raise ToolError(f"Invalid request ({status}): {detail or 'Validation failed.'}")
        if status == 503:
            raise ToolError(f"Company AI Hub unavailable (503): {detail or 'Backend service unavailable.'}")
        raise ToolError(
            f"Company AI Hub error ({status}): {detail or response.reason_phrase or 'Unexpected backend error.'}"
        )

    try:
        data = response.json()
    except ValueError as exc:
        raise ToolError("Company AI Hub API returned an invalid JSON response.") from exc

    if not isinstance(data, dict):
        return {"data": data}
    return data


mcp = MCPServer(
    name="pantry-company-ai-hub",
    title="Pantry Company AI Hub MCP",
    description=(
        "Remote MCP server exposing Company AI Hub tools over Streamable HTTP. "
        "Forwards founder bearer authentication directly to the deployed Company AI Hub REST API."
    ),
    instructions=(
        "Use these tools to read approved company context, list/create/update shared tasks, "
        "and invoke the Knowledge Agent or Operations Agent. All requests require the founder's "
        "Authorization: Bearer <token> header and preserve the hub's founder approval rules."
    ),
)


@mcp.custom_route("/health", methods=["GET"], include_in_schema=False)
async def health(_request: Request) -> JSONResponse:
    """Health check endpoint for Render and local diagnostics."""
    return JSONResponse(
        {
            "status": "ok",
            "service": "Pantry Company AI Hub MCP",
            "hub_api_url": get_hub_api_url(),
        }
    )


@mcp.tool()
async def get_company_context(ctx: Context[Any, Any]) -> dict[str, Any]:
    """Retrieve the company context snapshot, approved company memory, and approved decisions.

    Calls GET /api/hub/context. Unapproved memory proposals and pending decisions are
    excluded by the hub API, and the context snapshot's approval status is included in
    context.context_provenance.
    """
    return await call_hub_api(ctx, "GET", "/api/hub/context")


@mcp.tool()
async def list_company_tasks(
    ctx: Context[Any, Any],
    status: TaskStatus | None = None,
    assigned_to: str | None = None,
) -> dict[str, Any]:
    """Retrieve shared company tasks from the Company AI Hub.

    Calls GET /api/hub/tasks with optional status ('todo', 'doing', 'blocked', 'done')
    and assigned_to filters.
    """
    params: dict[str, str] = {}
    if status is not None:
        params["status"] = status
    if assigned_to is not None and assigned_to.strip():
        params["assigned_to"] = assigned_to.strip()
    return await call_hub_api(ctx, "GET", "/api/hub/tasks", params=params or None)


@mcp.tool()
async def create_company_task(
    ctx: Context[Any, Any],
    title: str,
    description: str = "",
    area: str = "operations",
    assigned_to: str | None = None,
    due_date: str | None = None,
    source: str = "Founder-created task",
) -> dict[str, Any]:
    """Create a shared task in the Company AI Hub.

    Calls POST /api/hub/tasks. New tasks start in 'todo' status and are logged to the
    shared company event trail under the authenticated founder.
    """
    body: dict[str, Any] = {
        "title": title,
        "description": description,
        "area": area,
        "assigned_to": assigned_to,
        "due_date": due_date,
        "source": source,
    }
    return await call_hub_api(ctx, "POST", "/api/hub/tasks", json_body=body)


@mcp.tool()
async def update_company_task(
    ctx: Context[Any, Any],
    task_id: str,
    status: TaskStatus | None = None,
    assigned_to: str | None = None,
    description: str | None = None,
) -> dict[str, Any]:
    """Update an existing shared task in the Company AI Hub.

    Calls PATCH /api/hub/tasks/{task_id}. Provide at least one of status
    ('todo', 'doing', 'blocked', 'done'), assigned_to, or description.
    """
    clean_id = task_id.strip()
    if not clean_id or any(ch in clean_id for ch in ("/", "\\", "?", "#")):
        raise ToolError("Invalid task_id.")

    body: dict[str, Any] = {}
    if status is not None:
        body["status"] = status
    if assigned_to is not None:
        body["assigned_to"] = assigned_to
    if description is not None:
        body["description"] = description

    if not body:
        raise ToolError("Provide at least one field to update: status, assigned_to, or description.")

    encoded_id = quote(clean_id, safe="")
    return await call_hub_api(ctx, "PATCH", f"/api/hub/tasks/{encoded_id}", json_body=body)


@mcp.tool()
async def ask_knowledge_agent(ctx: Context[Any, Any], question: str) -> dict[str, Any]:
    """Invoke the Company AI Hub Knowledge Agent to answer a question from approved records.

    Calls POST /api/hub/agents/knowledge_agent/run. The Knowledge Agent only retrieves
    approved context, approved memory, and approved decisions with provenance, and never
    treats unapproved proposals or draft context as approved company facts.
    """
    if not question.strip():
        raise ToolError("question must not be empty.")
    return await call_hub_api(
        ctx,
        "POST",
        "/api/hub/agents/knowledge_agent/run",
        json_body={"question": question},
    )


@mcp.tool()
async def run_operations_agent(
    ctx: Context[Any, Any],
    task_type: OperationsTaskType,
    payload: dict[str, Any] | None = None,
) -> dict[str, Any]:
    """Invoke the Company AI Hub Operations Agent.

    Calls POST /api/hub/agents/operations_agent/run.
    Supported task_type values:
    - 'standup_summary': summarize task counts, blockers, and unassigned tasks.
    - 'create_followup_tasks': pass payload={'action_items': [{'title': ..., ...}]}.
    - 'weekly_report': generate a draft weekly report requiring founder review.
    - 'customer_insight_handoff': pass payload={'insight': ..., 'source': ...}; creates
      a proposed memory entry (requiring a second founder's approval) and a linked task.
    """
    return await call_hub_api(
        ctx,
        "POST",
        "/api/hub/agents/operations_agent/run",
        json_body={"task_type": task_type, "payload": payload or {}},
    )


def create_app(host: str | None = None, stateless_http: bool = True) -> Starlette:
    """Create the Starlette ASGI app exposing the Streamable HTTP MCP endpoint at /mcp."""
    bind_host = host if host is not None else os.getenv("HOST", "0.0.0.0")
    return mcp.streamable_http_app(
        streamable_http_path="/mcp",
        stateless_http=stateless_http,
        host=bind_host,
    )


def main() -> None:
    host = os.getenv("HOST", "0.0.0.0")
    port = int(os.getenv("PORT", "8000"))
    uvicorn.run(
        create_app(host=host),
        host=host,
        port=port,
        log_level=mcp.settings.log_level.lower(),
    )


if __name__ == "__main__":
    main()
