"""Characterization tests: authentication endpoints (/api/auth/*)."""
from conftest import ADMIN, TEACHER_PASSWORD, auth_headers, login


def test_admin_login_returns_token_and_user_without_password(client):
    r = login(client, ADMIN["username"], ADMIN["password"])
    assert r.status_code == 200
    body = r.json()
    assert set(body) == {"token", "user"}
    assert set(body["user"]) == {"id", "username", "name", "role", "created_at"}
    assert body["user"]["username"] == "admin123"
    assert body["user"]["name"] == "Administrator"
    assert body["user"]["role"] == "admin"


def test_teacher_login_returns_teacher_role(client):
    r = login(client, "t_sagnik", TEACHER_PASSWORD)
    assert r.status_code == 200
    assert r.json()["user"]["role"] == "teacher"
    assert r.json()["user"]["name"] == "Sagnik Sir"


def test_wrong_password_is_rejected(client):
    r = login(client, ADMIN["username"], "wrong")
    assert r.status_code == 401
    assert r.json() == {"detail": "Invalid username or password"}


def test_unknown_user_gets_same_message_as_wrong_password(client):
    r = login(client, "nobody", "x")
    assert r.status_code == 401
    assert r.json() == {"detail": "Invalid username or password"}


def test_verify_with_valid_token(client, admin):
    r = client.get("/api/auth/verify", headers=admin)
    assert r.status_code == 200
    body = r.json()
    assert body["valid"] is True
    assert body["user"]["username"] == "admin123"


def test_verify_without_token_is_forbidden(client):
    # HTTPBearer rejects a missing header with 403 (not 401) in this FastAPI version.
    r = client.get("/api/auth/verify")
    assert r.status_code == 403


def test_verify_with_garbage_token(client):
    r = client.get("/api/auth/verify", headers={"Authorization": "Bearer not-a-jwt"})
    assert r.status_code == 401
    assert r.json() == {"detail": "Invalid token"}


def test_token_of_deleted_user_reports_invalid_token(client, admin):
    """Documents a defect: get_current_user raises 'User not found', but the broad
    `except Exception` replaces it with 'Invalid token'."""
    client.post("/api/users", headers=admin,
                json={"username": "temp", "password": "p", "name": "Temp"})
    temp = auth_headers(client, "temp", "p")
    uid = client.get("/api/auth/verify", headers=temp).json()["user"]["id"]
    client.delete(f"/api/users/{uid}", headers=admin)

    r = client.get("/api/auth/verify", headers=temp)
    assert r.status_code == 401
    assert r.json() == {"detail": "Invalid token"}
