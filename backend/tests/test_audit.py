def test_list_audit_logs(client):
    response = client.get("/api/v1/audit-logs")
    assert response.status_code == 200
    data = response.json()
    assert isinstance(data, list)
    assert len(data) >= 5
    first = data[0]
    assert "user" in first
    assert "action" in first
    assert "resource" in first
    assert "time" in first
    assert "ip" in first
    assert "detail" in first


def test_record_audit_log(client):
    response = client.post("/api/v1/audit-logs", json={
        "user": "Sarah Mitchell",
        "action": "Generated compliance audit package",
        "resource": "Audit Trail · Export",
        "detail": "Exported Q4 compliance logs."
    })
    assert response.status_code == 201
    data = response.json()
    assert data["action"] == "Generated compliance audit package"
