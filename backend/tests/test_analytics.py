def test_get_analytics_overview(client):
    response = client.get("/api/v1/analytics/overview")
    assert response.status_code == 200
    data = response.json()
    assert "total_customers" in data
    assert "pending_verifications" in data
    assert "high_risk_customers" in data
    assert "active_investigations" in data
    assert "kpis" in data
    assert "screening_activity" in data
    assert "risk_distribution" in data
    assert "investigation_trend" in data
    assert data["total_customers"] >= 12
    assert len(data["kpis"]) == 4
    assert len(data["risk_distribution"]) == 4


def test_get_screening_activity(client):
    response = client.get("/api/v1/analytics/screening-activity")
    assert response.status_code == 200
    data = response.json()
    assert isinstance(data, list)
    assert len(data) == 7
    first = data[0]
    assert "day" in first
    assert "sanctions" in first
    assert "pep" in first
    assert "adverse" in first


def test_get_investigation_trends(client):
    response = client.get("/api/v1/analytics/investigation-trends")
    assert response.status_code == 200
    data = response.json()
    assert isinstance(data, list)
    assert len(data) == 7
    first = data[0]
    assert "opened" in first
    assert "resolved" in first
