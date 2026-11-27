"""Characterization tests: break-period settings, demo data, app wiring."""


def test_break_settings_are_public_and_default_to_3(client):
    r = client.get("/api/settings/break-period")  # no auth header
    assert r.status_code == 200
    body = r.json()
    assert set(body) == {"id", "break_after_period", "updated_at"}
    assert body["id"] == "break_settings"
    assert body["break_after_period"] == 3


def test_admin_updates_break_via_query_parameter(client, admin):
    r = client.put("/api/settings/break-period?break_after=4", headers=admin)
    assert r.status_code == 200
    assert r.json() == {"break_after_period": 4}
    assert client.get("/api/settings/break-period").json()["break_after_period"] == 4


def test_break_only_after_period_3_or_4(client, admin):
    r = client.put("/api/settings/break-period?break_after=5", headers=admin)
    assert r.status_code == 400
    assert r.json() == {"detail": "Break can only be after period 3 or 4"}


def test_teacher_cannot_change_break(client, sagnik):
    r = client.put("/api/settings/break-period?break_after=4", headers=sagnik)
    assert r.status_code == 403


def test_clear_schedules_removes_schedules_and_changelogs(client, admin):
    entry = client.get("/api/schedules", headers=admin).json()[0]
    client.put(f"/api/schedules/{entry['id']}", headers=admin, json={"subject": "Z"})

    r = client.post("/api/demo/clear-schedules", headers=admin)
    assert r.status_code == 200
    assert r.json() == {"message": "All schedules cleared successfully", "status": "success"}
    assert client.get("/api/schedules", headers=admin).json() == []
    assert client.get("/api/changelogs", headers=admin).json() == []


def test_load_demo_schedules_restores_77_entries(client, admin):
    client.post("/api/demo/clear-schedules", headers=admin)
    r = client.post("/api/demo/load-schedules", headers=admin)
    assert r.status_code == 200
    assert r.json() == {"message": "Demo schedules loaded successfully", "status": "success"}
    assert len(client.get("/api/schedules", headers=admin).json()) == 77


def test_teacher_cannot_use_demo_endpoints(client, sagnik):
    assert client.post("/api/demo/load-schedules", headers=sagnik).status_code == 403
    assert client.post("/api/demo/clear-schedules", headers=sagnik).status_code == 403


def test_startup_seeding_is_idempotent(client, admin):
    """Re-running startup (a second app start on the same DB) must not duplicate data."""
    import server
    from fastapi.testclient import TestClient
    with TestClient(server.app):  # triggers the startup hook again
        pass
    assert len(client.get("/api/users", headers=admin).json()) == 5
    assert len(client.get("/api/schedules", headers=admin).json()) == 77


def test_all_routes_live_under_api_prefix(client):
    paths = {r.path for r in client.app.routes if hasattr(r, "methods")}
    api_paths = {p for p in paths if p.startswith("/api")}
    assert api_paths == {
        "/api/auth/login", "/api/auth/verify",
        "/api/users", "/api/users/{user_id}",
        "/api/schedules", "/api/schedules/{schedule_id}",
        "/api/settings/break-period", "/api/changelogs",
        "/api/demo/load-schedules", "/api/demo/clear-schedules",
    }


def test_cors_headers_present(client):
    r = client.options("/api/settings/break-period", headers={
        "Origin": "http://localhost:3000", "Access-Control-Request-Method": "GET"})
    assert r.status_code == 200
    assert "access-control-allow-origin" in r.headers
