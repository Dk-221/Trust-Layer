def test_export_customers_csv(client):
    response = client.get("/api/v1/reports/export?type=customers")
    assert response.status_code == 200
    assert response.headers["content-type"].startswith("text/csv")
    content = response.text
    assert "ID,Name,Email,Type,Company,Country,Risk Level,Risk Score,Status,Created" in content
    assert "Olivia Chen" in content


def test_export_cases_csv(client):
    response = client.get("/api/v1/reports/export?type=cases")
    assert response.status_code == 200
    content = response.text
    assert "Case ID,Customer,Risk,Analyst,Priority,Status,Created" in content
    assert "Marcus Williams" in content
