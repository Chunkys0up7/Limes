import json

from fastapi.testclient import TestClient

from src.app import app
from src.streaming.agui import AguiEventType, _agui_event


def test_health_returns_ok():
    client = TestClient(app)
    response = client.get("/health")
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "ok"
    assert data["service"] == "runtime"
    assert data["tenant"] == "poc-helvetia"


def test_agui_run_started_event():
    event = _agui_event(AguiEventType.RUN_STARTED, {"runId": "test-123", "threadId": "t-456"})
    parsed = json.loads(event)
    assert parsed["type"] == "RUN_STARTED"
    assert parsed["runId"] == "test-123"
    assert parsed["threadId"] == "t-456"


def test_agui_state_snapshot_event():
    event = _agui_event(
        AguiEventType.STATE_SNAPSHOT,
        {"runId": "r-1", "snapshot": {"status": "idle", "stamps": []}},
    )
    parsed = json.loads(event)
    assert parsed["type"] == "STATE_SNAPSHOT"
    assert parsed["snapshot"]["status"] == "idle"
    assert parsed["snapshot"]["stamps"] == []


def test_agui_custom_event():
    event = _agui_event(
        AguiEventType.CUSTOM,
        {"runId": "r-1", "name": "limes.stamp", "value": {"stage": "classify", "label": "CID"}},
    )
    parsed = json.loads(event)
    assert parsed["type"] == "CUSTOM"
    assert parsed["name"] == "limes.stamp"
    assert parsed["value"]["stage"] == "classify"


def test_copilot_endpoint_registered():
    routes = [route.path for route in app.routes]
    assert "/api/copilot" in routes
