def test_get_kyb_verification_queue(client):
    response = client.get("/api/v1/businesses/queue")
    assert response.status_code == 200
    data = response.json()
    assert "awaiting_review" in data
    assert "in_progress" in data
    assert "completed_today" in data
    assert "records" in data
    assert len(data["records"]) >= 1
    rec = data["records"][0]
    assert "customer_id" in rec
    assert "stage" in rec
    assert "type" in rec
