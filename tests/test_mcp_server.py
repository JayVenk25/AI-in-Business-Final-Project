from __future__ import annotations

import json
import logging
from contextlib import asynccontextmanager

import anyio
import httpx
from mcp import ClientSession
from mcp.client.streamable_http import streamable_http_client

import mcp_server
from app.main import app as hub_app

EXPECTED_TOOLS = {
    "get_company_context",
    "list_company_tasks",
    "create_company_task",
    "update_company_task",
    "ask_knowledge_agent",
    "run_operations_agent",
}


@asynccontextmanager
async def open_mcp_session(headers: dict[str, str] | None = None):
    """Connect an official MCP ClientSession to the Streamable HTTP /mcp endpoint."""
    asgi_app = mcp_server.create_app(host="0.0.0.0", stateless_http=True)
    async with asgi_app.router.lifespan_context(asgi_app):
        client = httpx.AsyncClient(
            transport=httpx.ASGITransport(app=asgi_app),
            base_url="http://mcp.test",
            headers=headers or {},
        )
        async with client:
            async with streamable_http_client("http://mcp.test/mcp", http_client=client) as (
                read_stream,
                write_stream,
            ):
                async with ClientSession(read_stream, write_stream) as session:
                    await session.initialize()
                    yield session


def _configure_hub_backend(tmp_path, monkeypatch, tokens: dict[str, str]):
    monkeypatch.setenv("APP_ENV", "development")
    monkeypatch.setenv("DB_PATH", str(tmp_path / "mcp_hub.db"))
    monkeypatch.setenv("HUB_TOKENS", json.dumps(tokens))
    monkeypatch.setenv("HUB_API_URL", "http://hub.test")

    def fake_create_http_client(base_url: str, timeout: float = 30.0) -> httpx.AsyncClient:
        return httpx.AsyncClient(
            transport=httpx.ASGITransport(app=hub_app),
            base_url=base_url,
            timeout=timeout,
        )

    monkeypatch.setattr(mcp_server, "create_http_client", fake_create_http_client)


def test_mcp_exposes_all_required_tools_and_health():
    async def run():
        asgi_app = mcp_server.create_app(host="0.0.0.0", stateless_http=True)
        async with asgi_app.router.lifespan_context(asgi_app):
            async with httpx.AsyncClient(
                transport=httpx.ASGITransport(app=asgi_app),
                base_url="http://mcp.test",
            ) as http_client:
                health = await http_client.get("/health")
                assert health.status_code == 200
                assert health.json()["status"] == "ok"

        async with open_mcp_session() as session:
            tools_result = await session.list_tools()
            tool_names = {tool.name for tool in tools_result.tools}
            assert EXPECTED_TOOLS.issubset(tool_names)

    anyio.run(run)


def test_mcp_forwards_bearer_tokens_for_task_and_context_operations(tmp_path, monkeypatch):
    _configure_hub_backend(
        tmp_path,
        monkeypatch,
        {"founder-one-secret": "Founder 1", "founder-two-secret": "Founder 2"},
    )

    async def run():
        async with hub_app.router.lifespan_context(hub_app):
            async with open_mcp_session({"Authorization": "Bearer founder-one-secret"}) as session_one:
                created = await session_one.call_tool(
                    "create_company_task",
                    {
                        "title": "Verify remote MCP handoff",
                        "description": "Ensure Founder 2 can see and update this task.",
                        "area": "engineering",
                        "assigned_to": "Founder 2",
                    },
                )
                assert not created.is_error
                created_data = json.loads(created.content[0].text)
                assert created_data["created_by"] == "Founder 1"
                assert created_data["status"] == "todo"
                task_id = created_data["id"]

                listed = await session_one.call_tool("list_company_tasks", {"status": "todo"})
                assert not listed.is_error
                listed_data = json.loads(listed.content[0].text)
                assert listed_data["actor"] == "Founder 1"
                assert any(item["id"] == task_id for item in listed_data["items"])

            async with open_mcp_session({"Authorization": "Bearer founder-two-secret"}) as session_two:
                updated = await session_two.call_tool(
                    "update_company_task",
                    {"task_id": task_id, "status": "doing"},
                )
                assert not updated.is_error
                updated_data = json.loads(updated.content[0].text)
                assert updated_data["updated_by"] == "Founder 2"
                assert updated_data["status"] == "doing"

                context = await session_two.call_tool("get_company_context", {})
                assert not context.is_error
                context_data = json.loads(context.content[0].text)
                assert context_data["actor"] == "Founder 2"
                assert context_data["approved_memory"] == []
                assert context_data["approved_decisions"] == []

    anyio.run(run)


def test_mcp_preserves_approval_rules_for_agents(tmp_path, monkeypatch):
    _configure_hub_backend(
        tmp_path,
        monkeypatch,
        {"founder-one-secret": "Founder 1", "founder-two-secret": "Founder 2"},
    )

    async def run():
        async with hub_app.router.lifespan_context(hub_app):
            async with open_mcp_session({"Authorization": "Bearer founder-one-secret"}) as session_one:
                knowledge = await session_one.call_tool(
                    "ask_knowledge_agent",
                    {"question": "Who is the target customer?"},
                )
                assert not knowledge.is_error
                knowledge_data = json.loads(knowledge.content[0].text)
                assert knowledge_data["requested_by"] == "Founder 1"
                assert knowledge_data["result"]["context_status"] == "proposed"
                assert knowledge_data["result"]["retrieved_sections"] == []

                handoff = await session_one.call_tool(
                    "run_operations_agent",
                    {
                        "task_type": "customer_insight_handoff",
                        "payload": {
                            "insight": "Busy students want 15-minute pantry meal filters.",
                            "source": "INT-MCP-01, 2026-12-14",
                        },
                    },
                )
                assert not handoff.is_error
                handoff_data = json.loads(handoff.content[0].text)
                proposal_id = handoff_data["result"]["memory_proposal_id"]

            async with open_mcp_session({"Authorization": "Bearer founder-two-secret"}) as session_two:
                context = await session_two.call_tool("get_company_context", {})
                assert not context.is_error
                context_data = json.loads(context.content[0].text)
                assert all(item["id"] != proposal_id for item in context_data["approved_memory"])

    anyio.run(run)


def test_mcp_auth_errors_and_never_exposes_tokens(tmp_path, monkeypatch, caplog):
    _configure_hub_backend(tmp_path, monkeypatch, {"valid-founder-token": "Founder 1"})
    secret_invalid_token = "wrong-secret-token-should-never-appear"
    basic_secret = "basic-secret-should-never-appear"

    async def run():
        async with hub_app.router.lifespan_context(hub_app):
            async with open_mcp_session() as unauth_session:
                missing = await unauth_session.call_tool("get_company_context", {})
                assert missing.is_error
                assert "Authentication required" in missing.content[0].text

            async with open_mcp_session({"Authorization": f"Basic {basic_secret}"}) as bad_scheme_session:
                bad_scheme = await bad_scheme_session.call_tool("get_company_context", {})
                assert bad_scheme.is_error
                assert "Invalid Authorization header format" in bad_scheme.content[0].text
                assert basic_secret not in bad_scheme.content[0].text

            async with open_mcp_session({"Authorization": f"Bearer {secret_invalid_token}"}) as invalid_session:
                rejected = await invalid_session.call_tool("get_company_context", {})
                assert rejected.is_error
                assert "401" in rejected.content[0].text
                assert secret_invalid_token not in rejected.content[0].text

    with caplog.at_level(logging.DEBUG):
        anyio.run(run)

    assert secret_invalid_token not in caplog.text
    assert basic_secret not in caplog.text


def test_mcp_handles_backend_connection_failure(monkeypatch):
    monkeypatch.setenv("HUB_API_URL", "https://unreachable.invalid")
    secret_token = "founder-secret-during-outage"

    class FailingTransport(httpx.AsyncBaseTransport):
        async def handle_async_request(self, request: httpx.Request) -> httpx.Response:
            raise httpx.ConnectError("Connection refused", request=request)

    def failing_client(base_url: str, timeout: float = 30.0) -> httpx.AsyncClient:
        return httpx.AsyncClient(transport=FailingTransport(), base_url=base_url, timeout=timeout)

    monkeypatch.setattr(mcp_server, "create_http_client", failing_client)

    async def run():
        async with open_mcp_session({"Authorization": f"Bearer {secret_token}"}) as session:
            result = await session.call_tool("list_company_tasks", {})
            assert result.is_error
            assert "Unable to reach the Company AI Hub API" in result.content[0].text
            assert secret_token not in result.content[0].text

    anyio.run(run)
