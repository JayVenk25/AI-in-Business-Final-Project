import json

from fastapi.testclient import TestClient

from app.main import app


def test_memory_requires_second_founder_approval(tmp_path, monkeypatch):
    monkeypatch.setenv("APP_ENV", "development")
    monkeypatch.setenv("DB_PATH", str(tmp_path / "hub.db"))
    monkeypatch.setenv("HUB_TOKENS", json.dumps({"token-one": "Founder 1", "token-two": "Founder 2"}))

    with TestClient(app) as client:
        proposal = client.post(
            "/api/hub/memory/proposals",
            headers={"Authorization": "Bearer token-one"},
            json={"category": "customer_insight", "content": "Test participants want a shorter ingredient entry flow.", "source": "INT-TEST, 2026-12-13, anonymized notes"},
        )
        assert proposal.status_code == 200
        memory_id = proposal.json()["id"]

        self_approval = client.post(
            f"/api/hub/memory/{memory_id}/approve",
            headers={"Authorization": "Bearer token-one"},
        )
        assert self_approval.status_code == 403

        approved = client.post(
            f"/api/hub/memory/{memory_id}/approve",
            headers={"Authorization": "Bearer token-two"},
        )
        assert approved.status_code == 200
        assert approved.json()["status"] == "approved"

        context = client.get("/api/hub/context", headers={"Authorization": "Bearer token-two"})
        assert context.status_code == 200
        assert any(entry["id"] == memory_id for entry in context.json()["approved_memory"])


def test_task_handoff_creates_shared_event_trail(tmp_path, monkeypatch):
    monkeypatch.setenv("APP_ENV", "development")
    monkeypatch.setenv("DB_PATH", str(tmp_path / "tasks.db"))
    monkeypatch.setenv("HUB_TOKENS", json.dumps({"token-one": "Founder 1", "token-two": "Founder 2"}))

    with TestClient(app) as client:
        created = client.post(
            "/api/hub/tasks",
            headers={"Authorization": "Bearer token-one"},
            json={"title": "Review mobile recipe cards", "description": "Check recipe card readability on phone.", "area": "product", "assigned_to": "Founder 2"},
        )
        assert created.status_code == 200
        task_id = created.json()["id"]

        updated = client.patch(
            f"/api/hub/tasks/{task_id}",
            headers={"Authorization": "Bearer token-two"},
            json={"status": "doing"},
        )
        assert updated.status_code == 200
        assert updated.json()["status"] == "doing"

        events = client.get("/api/hub/events", headers={"Authorization": "Bearer token-one"})
        assert events.status_code == 200
        event_types = [event["event_type"] for event in events.json()["items"]]
        assert "task.created" in event_types
        assert "task.updated" in event_types


def test_shared_context_requires_two_distinct_founders(tmp_path, monkeypatch):
    monkeypatch.setenv("APP_ENV", "development")
    monkeypatch.setenv("DB_PATH", str(tmp_path / "context.db"))
    monkeypatch.setenv("HUB_TOKENS", json.dumps({"token-one": "Founder 1", "token-two": "Founder 2"}))

    with TestClient(app) as client:
        first = client.post("/api/hub/context/approve", headers={"Authorization": "Bearer token-one"})
        assert first.status_code == 200
        assert first.json()["status"] == "proposed"
        assert len(first.json()["approvers"]) == 1

        repeat = client.post("/api/hub/context/approve", headers={"Authorization": "Bearer token-one"})
        assert repeat.status_code == 200
        assert len(repeat.json()["approvers"]) == 1

        second = client.post("/api/hub/context/approve", headers={"Authorization": "Bearer token-two"})
        assert second.status_code == 200
        assert second.json()["status"] == "approved"


def test_knowledge_agent_withholds_unapproved_context(tmp_path, monkeypatch):
    monkeypatch.setenv("APP_ENV", "development")
    monkeypatch.setenv("DB_PATH", str(tmp_path / "agent.db"))
    monkeypatch.setenv("HUB_TOKENS", json.dumps({"token-one": "Founder 1", "token-two": "Founder 2"}))

    with TestClient(app) as client:
        headers_one = {"Authorization": "Bearer token-one"}
        headers_two = {"Authorization": "Bearer token-two"}
        before = client.post("/api/hub/agents/knowledge_agent/run", headers=headers_one, json={"question": "Who is the target customer?"})
        assert before.status_code == 200
        assert before.json()["result"]["context_status"] == "proposed"
        assert before.json()["result"]["retrieved_sections"] == []
        client.post("/api/hub/context/approve", headers=headers_one)
        client.post("/api/hub/context/approve", headers=headers_two)
        after = client.post("/api/hub/agents/knowledge_agent/run", headers=headers_two, json={"question": "Who is the target customer?"})
        assert after.status_code == 200
        assert after.json()["result"]["context_status"] == "approved"
        assert any(section["section"] == "customer" for section in after.json()["result"]["retrieved_sections"])


def test_standard_decision_needs_two_votes_reserved_decision_needs_three(tmp_path, monkeypatch):
    monkeypatch.setenv("APP_ENV", "development")
    monkeypatch.setenv("DB_PATH", str(tmp_path / "decisions.db"))
    monkeypatch.setenv("HUB_TOKENS", json.dumps({"token-one": "Founder 1", "token-two": "Founder 2", "token-three": "Founder 3"}))

    with TestClient(app) as client:
        headers = [
            {"Authorization": "Bearer token-one"},
            {"Authorization": "Bearer token-two"},
            {"Authorization": "Bearer token-three"},
        ]
        standard = client.post("/api/hub/decisions/proposals", headers=headers[0], json={
            "title": "Choose first discovery segment", "options": ["GT students", "Local home cooks"],
            "recommendation": "Start with GT students", "rationale": "They are directly reachable for quick interviews."
        }).json()["id"]
        first_vote = client.post(f"/api/hub/decisions/{standard}/approve", headers=headers[0])
        assert first_vote.json()["status"] == "proposed"
        second_vote = client.post(f"/api/hub/decisions/{standard}/approve", headers=headers[1])
        assert second_vote.json()["status"] == "approved"

        reserved = client.post("/api/hub/decisions/proposals", headers=headers[0], json={
            "title": "Approve ownership restructuring", "options": ["Keep ownership", "Change ownership"],
            "recommendation": "Do not change without full agreement", "rationale": "Ownership is a reserved founder decision.",
            "requires_unanimity": True
        }).json()["id"]
        assert client.post(f"/api/hub/decisions/{reserved}/approve", headers=headers[0]).json()["status"] == "proposed"
        assert client.post(f"/api/hub/decisions/{reserved}/approve", headers=headers[1]).json()["status"] == "proposed"
        assert client.post(f"/api/hub/decisions/{reserved}/approve", headers=headers[2]).json()["status"] == "approved"
