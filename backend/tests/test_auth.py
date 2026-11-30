def test_login_success(client):
    response = client.post("/api/v1/auth/login", json={
        "email": "sarah.mitchell@northstar.com",
        "password": "Password123!"
    })
    assert response.status_code == 200
    data = response.json()
    assert "access_token" in data
    assert data["token_type"] == "bearer"
    assert data["user"]["email"] == "sarah.mitchell@northstar.com"
    assert data["user"]["role"] == "Compliance Analyst"


def test_login_invalid_password(client):
    response = client.post("/api/v1/auth/login", json={
        "email": "sarah.mitchell@northstar.com",
        "password": "WrongPassword!"
    })
    assert response.status_code == 401
    assert "Incorrect email or password" in response.json()["detail"]


def test_register_new_user(client):
    response = client.post("/api/v1/auth/register", json={
        "name": "Alex Mercer",
        "email": "alex.mercer@trustlayer.io",
        "password": "SecurePassword123!",
        "role": "Compliance Analyst"
    })
    assert response.status_code == 200
    data = response.json()
    assert data["user"]["name"] == "Alex Mercer"
    assert data["user"]["email"] == "alex.mercer@trustlayer.io"
    assert "access_token" in data


def test_register_duplicate_email(client):
    response = client.post("/api/v1/auth/register", json={
        "name": "Sarah Duplicate",
        "email": "sarah.mitchell@northstar.com",
        "password": "Password123!",
    })
    assert response.status_code == 400
    assert "already exists" in response.json()["detail"]


def test_get_current_user_me(client, auth_headers):
    response = client.get("/api/v1/auth/me", headers=auth_headers)
    assert response.status_code == 200
    data = response.json()
    assert data["email"] == "sarah.mitchell@northstar.com"
