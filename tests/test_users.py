def test_register_user(client):
    response = client.post("/api/v1/users/", json={
        "email": "test@example.com",
        "full_name": "Test User",
        "password": "secret123",
    })
    assert response.status_code == 201
    data = response.json()
    assert data["data"]["email"] == "test@example.com"


def test_register_duplicate_email(client):
    payload = {"email": "dup@example.com", "full_name": "Dup", "password": "secret"}
    client.post("/api/v1/users/", json=payload)
    response = client.post("/api/v1/users/", json=payload)
    assert response.status_code == 409


def test_login(client):
    client.post("/api/v1/users/", json={
        "email": "login@example.com",
        "full_name": "Login User",
        "password": "secret123",
    })
    response = client.post("/api/v1/auth/login", data={
        "username": "login@example.com",
        "password": "secret123",
    })
    assert response.status_code == 200
    data = response.json()
    assert "access_token" in data["data"]
    assert "refresh_token" in data["data"]


def test_get_me(client):
    client.post("/api/v1/users/", json={
        "email": "me@example.com",
        "full_name": "Me User",
        "password": "secret123",
    })
    login = client.post("/api/v1/auth/login", data={
        "username": "me@example.com",
        "password": "secret123",
    })
    token = login.json()["data"]["access_token"]
    response = client.get("/api/v1/users/me", headers={"Authorization": f"Bearer {token}"})
    assert response.status_code == 200
    assert response.json()["data"]["email"] == "me@example.com"
