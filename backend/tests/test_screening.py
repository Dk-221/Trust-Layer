def test_list_screenings(client):
    response = client.get("/api/v1/screening")
    assert response.status_code == 200
    data = response.json()
    assert isinstance(data, list)
    assert len(data) >= 5
    first = data[0]
    assert "id" in first
    assert "subject" in first
    assert "category" in first
    assert "matchedEntity" in first
    assert "confidence" in first
    assert "status" in first


def test_execute_screening_match(client):
    response = client.post("/api/v1/screening", json={
        "subject": "Elena Petrova",
        "category": "Sanctions",
        "threshold": 50
    })
    assert response.status_code == 200
    data = response.json()
    assert data["matches_found"] >= 1
    match = data["results"][0]
    assert match["category"] == "Sanctions"
    assert match["confidence"] >= 80
    assert "explanation" in match


def test_screening_review_decision(client):
    response = client.post("/api/v1/screening/SCR-90812/review", json={
        "decision": "Escalated",
        "notes": "Reviewed with senior compliance manager; routing for enhanced due diligence."
    })
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "Escalated"


def test_add_screening_note(client):
    response = client.post("/api/v1/screening/SCR-90812/notes", json={
        "note": "Document corroboration requested from applicant.",
        "author_name": "Sarah Mitchell"
    })
    assert response.status_code == 200
    assert response.json()["message"] == "Note recorded successfully"
