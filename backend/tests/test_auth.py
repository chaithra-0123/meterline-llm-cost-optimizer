import main
from fastapi.testclient import TestClient

client = TestClient(main.app)


def test_register_creates_account_and_returns_session(tmp_path, monkeypatch):
    monkeypatch.setattr(main, "DATABASE_PATH", tmp_path / "test.db")
    main.initialize_database()
    response = client.post("/auth/register", json={
        "name": "Chaitra 12", "email": "chaitra@example.com",
        "phone": "9876543210", "password": "Strong@123",
    })
    assert response.status_code == 200
    assert response.json()["token"]
    assert response.json()["user"]["email"] == "chaitra@example.com"


def test_register_rejects_invalid_phone(tmp_path, monkeypatch):
    monkeypatch.setattr(main, "DATABASE_PATH", tmp_path / "test.db")
    main.initialize_database()
    response = client.post("/auth/register", json={
        "name": "Chaitra", "email": "chaitra@example.com",
        "phone": "12345", "password": "Strong@123",
    })
    assert response.status_code == 422


def test_register_rejects_weak_password(tmp_path, monkeypatch):
    monkeypatch.setattr(main, "DATABASE_PATH", tmp_path / "test.db")
    main.initialize_database()
    response = client.post("/auth/register", json={
        "name": "Chaitra", "email": "chaitra@example.com",
        "phone": "9876543210", "password": "password",
    })
    assert response.status_code == 422
    assert "Password needs" in response.json()["detail"]


def test_login_accepts_registered_account(tmp_path, monkeypatch):
    monkeypatch.setattr(main, "DATABASE_PATH", tmp_path / "test.db")
    main.initialize_database()
    client.post("/auth/register", json={
        "name": "Chaitra", "email": "chaitra@example.com",
        "phone": "9876543210", "password": "Strong@123",
    })
    response = client.post("/auth/login", json={
        "email": "chaitra@example.com", "password": "Strong@123",
    })
    assert response.status_code == 200
    assert response.json()["user"]["name"] == "Chaitra"


def test_login_rejects_wrong_password(tmp_path, monkeypatch):
    monkeypatch.setattr(main, "DATABASE_PATH", tmp_path / "test.db")
    main.initialize_database()
    client.post("/auth/register", json={
        "name": "Chaitra", "email": "chaitra@example.com",
        "phone": "9876543210", "password": "Strong@123",
    })
    response = client.post("/auth/login", json={
        "email": "chaitra@example.com", "password": "Wrong@123",
    })
    assert response.status_code == 401
