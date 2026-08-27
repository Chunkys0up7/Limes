"""Leakguard edge session service tests."""

import pytest
from fastapi.testclient import TestClient

from src.server import app


@pytest.fixture
def client():
    return TestClient(app)


def test_health(client):
    r = client.get("/health")
    assert r.status_code == 200
    assert r.json()["service"] == "leakguard"


def test_store_and_retrieve_reid_map(client):
    payload = {
        "session_id": "sess-001",
        "entries": [
            {"placeholder": "<IBAN_CH_0>", "original": "CH93 0076 2011 6238 5295 7", "entity_type": "IBAN_CH"},
            {"placeholder": "<PERSON_0>", "original": "Hans Müller", "entity_type": "PERSON"},
        ],
    }
    r = client.post("/sessions/sess-001/reid-map", json=payload)
    assert r.status_code == 201
    assert r.json()["entry_count"] == 2

    r = client.get("/sessions/sess-001/reid-map")
    assert r.status_code == 200
    data = r.json()
    assert len(data["entries"]) == 2
    assert data["entries"][0]["placeholder"] == "<IBAN_CH_0>"


def test_missing_session_returns_404(client):
    r = client.get("/sessions/nonexistent/reid-map")
    assert r.status_code == 404


def test_delete_reid_map(client):
    payload = {
        "session_id": "sess-del",
        "entries": [
            {"placeholder": "<AHV_NR_0>", "original": "756.1234.5678.97", "entity_type": "AHV_NR"},
        ],
    }
    client.post("/sessions/sess-del/reid-map", json=payload)
    r = client.delete("/sessions/sess-del/reid-map")
    assert r.status_code == 204

    r = client.get("/sessions/sess-del/reid-map")
    assert r.status_code == 404


def test_reid_map_isolation(client):
    """Two sessions must not leak data to each other."""
    client.post("/sessions/sess-a/reid-map", json={
        "session_id": "sess-a",
        "entries": [{"placeholder": "<PERSON_0>", "original": "Alice", "entity_type": "PERSON"}],
    })
    client.post("/sessions/sess-b/reid-map", json={
        "session_id": "sess-b",
        "entries": [{"placeholder": "<PERSON_0>", "original": "Bob", "entity_type": "PERSON"}],
    })

    a = client.get("/sessions/sess-a/reid-map").json()
    b = client.get("/sessions/sess-b/reid-map").json()
    assert a["entries"][0]["original"] == "Alice"
    assert b["entries"][0]["original"] == "Bob"
