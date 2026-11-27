"""Characterization tests: user management (/api/users)."""
from conftest import TEACHERS, login


def test_admin_lists_all_seeded_users_without_password_hash(client, admin):
    r = client.get("/api/users", headers=admin)
    assert r.status_code == 200
    users = r.json()
    assert len(users) == 5  # 1 admin + 4 teachers
    assert {u["username"] for u in users} == {"admin123", *TEACHERS}
    for u in users:
        assert "password_hash" not in u
        assert set(u) == {"id", "username", "name", "role", "created_at"}


def test_teacher_cannot_list_users(client, sagnik):
    r = client.get("/api/users", headers=sagnik)
    assert r.status_code == 403
    assert r.json() == {"detail": "Admin access required"}


def test_admin_creates_teacher_with_default_role(client, admin):
    r = client.post("/api/users", headers=admin,
                    json={"username": "t_new", "password": "secret", "name": "New Sir"})
    assert r.status_code == 200
    body = r.json()
    assert body["username"] == "t_new"
    assert body["role"] == "teacher"
    assert "password_hash" not in body and "password" not in body
    assert login(client, "t_new", "secret").status_code == 200


def test_create_user_accepts_any_role_string(client, admin):
    """Documents a defect: role is an unvalidated free-text string."""
    r = client.post("/api/users", headers=admin,
                    json={"username": "x", "password": "p", "name": "X", "role": "superuser"})
    assert r.status_code == 200
    assert r.json()["role"] == "superuser"


def test_duplicate_username_rejected(client, admin):
    r = client.post("/api/users", headers=admin,
                    json={"username": "t_sagnik", "password": "p", "name": "Dup"})
    assert r.status_code == 400
    assert r.json() == {"detail": "Username already exists"}


def test_teacher_cannot_create_user(client, sagnik):
    r = client.post("/api/users", headers=sagnik,
                    json={"username": "y", "password": "p", "name": "Y"})
    assert r.status_code == 403


def test_delete_user_also_deletes_their_schedules(client, admin):
    users = client.get("/api/users", headers=admin).json()
    sagnik_id = next(u["id"] for u in users if u["username"] == "t_sagnik")

    r = client.delete(f"/api/users/{sagnik_id}", headers=admin)
    assert r.status_code == 200
    assert r.json() == {"message": "User deleted successfully"}

    remaining = client.get("/api/schedules", headers=admin).json()
    assert all(s["teacher_id"] != sagnik_id for s in remaining)
    assert len(remaining) == 77 - 20


def test_delete_user_keeps_their_changelogs(client, admin):
    """Documents a defect: cascade delete covers schedules but not changelogs."""
    users = client.get("/api/users", headers=admin).json()
    sagnik_id = next(u["id"] for u in users if u["username"] == "t_sagnik")
    sched = client.get(f"/api/schedules?teacher_id={sagnik_id}", headers=admin).json()[0]
    client.put(f"/api/schedules/{sched['id']}", headers=admin, json={"subject": "Changed"})

    client.delete(f"/api/users/{sagnik_id}", headers=admin)
    logs = client.get(f"/api/changelogs?teacher_id={sagnik_id}", headers=admin).json()
    assert len(logs) == 1


def test_delete_unknown_user_404(client, admin):
    r = client.delete("/api/users/does-not-exist", headers=admin)
    assert r.status_code == 404
    assert r.json() == {"detail": "User not found"}


def test_teacher_cannot_delete_user(client, sagnik):
    r = client.delete("/api/users/anything", headers=sagnik)
    assert r.status_code == 403
