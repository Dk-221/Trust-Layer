def test_get_active_investigation(client):
    response = client.get("/api/v1/investigations/active")
    assert response.status_code == 200
    data = response.json()
    assert data["id"] == "INV-2026-0184"
    assert "timeline" in data
    assert "evidence" in data
    assert len(data["timeline"]) >= 3


def test_patch_investigation(client):
    response = client.patch("/api/v1/investigations/INV-2026-0184", json={
        "status": "Submitted for review",
        "priority": "High"
    })
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "Submitted for review"
    assert data["priority"] == "High"


def test_ai_assistant_query(client):
    response = client.post("/api/v1/investigations/assistant", json={
        "prompt": "Identify suspicious patterns in cross-border transfers",
        "investigation_id": "INV-2026-0184"
    })
    assert response.status_code == 200
    data = response.json()
    assert "analysis" in data
    assert "disclaimer" in data
    assert "Cross-Border" in data["analysis"] or "pattern" in data["analysis"].lower()
