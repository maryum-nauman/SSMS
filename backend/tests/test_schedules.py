"""Characterization tests: timetable entries (/api/schedules) and change logs."""
from conftest import TEACHER_PASSWORD, auth_headers

SCHEDULE_FIELDS = {"id", "teacher_id", "teacher_name", "day", "period",
                   "subject", "class_name", "updated_at"}
SEEDED_COUNTS = {"Sagnik Sir": 20, "Nadeem Sir": 19, "Prinshu Sir": 19, "Abhishek Sir": 19}


def _teacher_id(client, admin, username):
    users = client.get("/api/users", headers=admin).json()
    return next(u["id"] for u in users if u["username"] == username)


# ---------- read ----------

def test_admin_sees_all_seeded_schedules(client, admin):
    r = client.get("/api/schedules", headers=admin)
    assert r.status_code == 200
    data = r.json()
    assert len(data) == 77
    assert set(data[0]) == SCHEDULE_FIELDS
    for name, n in SEEDED_COUNTS.items():
        assert sum(1 for s in data if s["teacher_name"] == name) == n


def test_admin_can_filter_by_teacher(client, admin):
    tid = _teacher_id(client, admin, "t_nadeem")
    data = client.get(f"/api/schedules?teacher_id={tid}", headers=admin).json()
    assert len(data) == 19
    assert {s["teacher_id"] for s in data} == {tid}


def test_teacher_sees_only_own_schedule_and_filter_is_ignored(client, admin, sagnik):
    nadeem_id = _teacher_id(client, admin, "t_nadeem")
    data = client.get(f"/api/schedules?teacher_id={nadeem_id}", headers=sagnik).json()
    assert len(data) == 20
    assert {s["teacher_name"] for s in data} == {"Sagnik Sir"}


def test_schedules_require_authentication(client):
    assert client.get("/api/schedules").status_code == 403


# ---------- create ----------

def _new_entry(client, admin, **overrides):
    tid = _teacher_id(client, admin, "t_sagnik")
    body = {"teacher_id": tid, "teacher_name": "Sagnik Sir", "day": "Monday",
            "period": 8, "subject": "Robotics", "class_name": "Grade 8Z"}
    body.update(overrides)
    return client.post("/api/schedules", headers=admin, json=body)


def test_admin_creates_schedule_entry(client, admin):
    r = _new_entry(client, admin)
    assert r.status_code == 200
    body = r.json()
    assert set(body) == SCHEDULE_FIELDS
    assert body["subject"] == "Robotics" and body["period"] == 8
    assert len(client.get("/api/schedules", headers=admin).json()) == 78


def test_same_class_same_slot_is_a_conflict(client, admin):
    # Seed data: Monday period 1 -> Grade 10A (Sagnik, Mathematics)
    r = _new_entry(client, admin, day="Monday", period=1, class_name="Grade 10A")
    assert r.status_code == 400
    assert r.json() == {"detail": "Schedule conflict: This class already has a lesson at this time"}


def test_teacher_double_booking_is_NOT_detected(client, admin):
    """Documents a defect: README promises double-booking prevention, but the
    conflict check only looks at (day, period, class_name), not at the teacher.
    Sagnik already teaches Monday P1; a second class at the same time is accepted."""
    r = _new_entry(client, admin, day="Monday", period=1, class_name="Grade 7Q")
    assert r.status_code == 200


def test_out_of_range_period_and_bad_day_are_accepted(client, admin):
    """Documents a defect: no validation of day names or period range (1-8)."""
    r = _new_entry(client, admin, day="Funday", period=42, class_name="Grade X")
    assert r.status_code == 200


def test_teacher_cannot_create_schedule(client, admin, sagnik):
    tid = _teacher_id(client, admin, "t_sagnik")
    r = client.post("/api/schedules", headers=sagnik, json={
        "teacher_id": tid, "teacher_name": "Sagnik Sir", "day": "Monday",
        "period": 8, "subject": "S", "class_name": "C"})
    assert r.status_code == 403


# ---------- update + changelog ----------

def _first_sagnik_entry(client, admin):
    tid = _teacher_id(client, admin, "t_sagnik")
    rows = client.get(f"/api/schedules?teacher_id={tid}", headers=admin).json()
    return next(s for s in rows if s["day"] == "Monday" and s["period"] == 1)


def test_update_changes_fields_and_writes_changelog(client, admin, sagnik):
    entry = _first_sagnik_entry(client, admin)  # Mathematics - Grade 10A
    r = client.put(f"/api/schedules/{entry['id']}", headers=admin,
                   json={"subject": "Calculus"})
    assert r.status_code == 200
    body = r.json()
    assert body["subject"] == "Calculus"
    assert body["class_name"] == "Grade 10A"
    assert body["updated_at"] != entry["updated_at"]

    logs = client.get("/api/changelogs", headers=sagnik).json()
    assert len(logs) == 1
    log = logs[0]
    assert log["schedule_id"] == entry["id"]
    assert log["old_value"] == "Mathematics - Grade 10A"
    assert log["new_value"] == "Calculus - Grade 10A"
    assert log["changed_by"] == "Administrator"
    assert log["day"] == "Monday" and log["period"] == 1


def test_update_with_identical_values_writes_no_changelog(client, admin):
    entry = _first_sagnik_entry(client, admin)
    r = client.put(f"/api/schedules/{entry['id']}", headers=admin,
                   json={"subject": entry["subject"], "class_name": entry["class_name"]})
    assert r.status_code == 200
    assert client.get("/api/changelogs", headers=admin).json() == []


def test_update_does_not_check_conflicts(client, admin):
    """Documents a defect: moving an entry to a class that is already busy in that
    slot is accepted (conflict check exists only on create)."""
    entry = _first_sagnik_entry(client, admin)  # Monday P1, Grade 10A
    # Nadeem teaches Grade 11A on Monday P1 in the seed data.
    r = client.put(f"/api/schedules/{entry['id']}", headers=admin,
                   json={"class_name": "Grade 11A"})
    assert r.status_code == 200


def test_update_unknown_schedule_404(client, admin):
    r = client.put("/api/schedules/nope", headers=admin, json={"subject": "X"})
    assert r.status_code == 404
    assert r.json() == {"detail": "Schedule not found"}


def test_teacher_cannot_update(client, admin, sagnik):
    entry = _first_sagnik_entry(client, admin)
    r = client.put(f"/api/schedules/{entry['id']}", headers=sagnik, json={"subject": "X"})
    assert r.status_code == 403


def test_changelogs_newest_first_and_scoped_to_teacher(client, admin, sagnik, nadeem):
    entry = _first_sagnik_entry(client, admin)
    client.put(f"/api/schedules/{entry['id']}", headers=admin, json={"subject": "A"})
    client.put(f"/api/schedules/{entry['id']}", headers=admin, json={"subject": "B"})

    logs = client.get("/api/changelogs", headers=sagnik).json()
    assert [l["new_value"] for l in logs] == ["B - Grade 10A", "A - Grade 10A"]
    assert client.get("/api/changelogs", headers=nadeem).json() == []
    assert len(client.get("/api/changelogs", headers=admin).json()) == 2


# ---------- delete ----------

def test_admin_deletes_schedule(client, admin):
    entry = _first_sagnik_entry(client, admin)
    r = client.delete(f"/api/schedules/{entry['id']}", headers=admin)
    assert r.status_code == 200
    assert r.json() == {"message": "Schedule deleted successfully"}
    assert len(client.get("/api/schedules", headers=admin).json()) == 76


def test_delete_unknown_schedule_404(client, admin):
    r = client.delete("/api/schedules/nope", headers=admin)
    assert r.status_code == 404
    assert r.json() == {"detail": "Schedule not found"}


def test_teacher_cannot_delete_schedule(client, admin, sagnik):
    entry = _first_sagnik_entry(client, admin)
    assert client.delete(f"/api/schedules/{entry['id']}", headers=sagnik).status_code == 403
