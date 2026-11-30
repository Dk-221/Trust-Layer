def test_list_cases(client):
    response = client.get("/api/v1/cases")
    assert response.status_code == 200
    data = response.json()
    assert isinstance(data, list)
    assert len(data) >= 6
    first = data[0]
    assert "id" in first
    assert "customer" in first
    assert "risk" in first
    assert "analyst" in first
    assert "priority" in first
    assert "status" in first
    assert "created" in first


def test_create_case(client):
    response = client.post("/api/v1/cases", json={
        "customer_name": "Test Subject",
        "risk": "Medium",
        "priority": "High",
        "analyst_name": "Daniel Kim",
        "status": "Open"
    })
    assert response.status_code == 201
    data = response.json()
    assert data["customer"] == "Test Subject"
    assert data["analyst"] == "Daniel Kim"
    assert data["id"].startswith("CASE-")


def test_update_case(client):
    response = client.patch("/api/v1/cases/CASE-1042", json={
        "status": "Resolved",
        "resolution_notes": "Identity confirmed and cleared by compliance officer."
    })
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "Resolved"


def test_add_case_note(client):
    response = client.post("/api/v1/cases/CASE-1042/notes?note=Reviewed+transaction+thresholds")
    assert response.status_code == 200
    assert response.json()["message"] == "Case note saved."
