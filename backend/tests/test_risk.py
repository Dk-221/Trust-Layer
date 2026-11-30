def test_get_portfolio_risk_overview(client):
    response = client.get("/api/v1/risk/overview")
    assert response.status_code == 200
    data = response.json()
    assert "portfolio_health" in data
    assert "distribution" in data
    assert "highest_risk" in data
    assert "factors" in data
    assert len(data["distribution"]) == 4


def test_assess_customer_risk(client):
    response = client.get("/api/v1/risk/CUS-28490")
    assert response.status_code == 200
    data = response.json()
    assert "risk_score" in data
    assert "risk_level" in data
    assert "factors" in data
    assert "explanation" in data
    assert data["customer_id"] == "CUS-28490"
