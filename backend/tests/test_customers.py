def test_list_customers(client):
    response = client.get("/api/v1/customers")
    assert response.status_code == 200
    data = response.json()
    assert isinstance(data, list)
    assert len(data) >= 12
    # Verify expected schema fields
    first = data[0]
    assert "id" in first
    assert "name" in first
    assert "email" in first
    assert "risk" in first
    assert "score" in first
    assert "status" in first
    assert "created" in first
    assert "initials" in first


def test_list_customers_paginated(client):
    response = client.get("/api/v1/customers?page=1&page_size=6&paginated=true")
    assert response.status_code == 200
    data = response.json()
    assert "items" in data
    assert "total" in data
    assert "page" in data
    assert len(data["items"]) == 6
    assert data["total"] >= 12


def test_filter_customers_by_status(client):
    response = client.get("/api/v1/customers?filter=Verified")
    assert response.status_code == 200
    data = response.json()
    for item in data:
        assert item["status"] == "Verified"


def test_get_customer_detail(client):
    response = client.get("/api/v1/customers/CUS-28490")
    assert response.status_code == 200
    data = response.json()
    assert data["id"] == "CUS-28490"
    assert data["name"] == "Marcus Williams"
    assert "documents" in data
    assert "factors" in data
    assert "timeline" in data


def test_create_customer(client):
    payload = {
        "name": "Evelyn Reed",
        "email": "evelyn.reed@acmecorp.com",
        "type": "Business",
        "company": "Acme Corp Ltd",
        "country": "United States",
    }
    response = client.post("/api/v1/customers", json=payload)
    assert response.status_code == 201
    data = response.json()
    assert data["name"] == "Evelyn Reed"
    assert data["company"] == "Acme Corp Ltd"
    assert data["id"].startswith("CUS-")
    assert data["status"] == "Pending"
    assert data["initials"] == "ER"


def test_update_customer(client):
    response = client.patch("/api/v1/customers/CUS-28490", json={
        "status": "Verified",
        "risk": "Low",
        "score": 15
    })
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "Verified"
    assert data["risk"] == "Low"
    assert data["score"] == 15
