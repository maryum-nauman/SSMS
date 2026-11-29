"""
Test harness for the SSMS backend.

These are CHARACTERIZATION tests: they record what the ORIGINAL system does
(tag `original-baseline`) so that every refactoring step can be checked for
"no change in external behaviour". Run them before and after each change:

    cd backend
    pip install -r requirements-dev.txt
    pytest -v

MongoDB is replaced by an in-memory fake (mongomock-motor), so no database
server is needed. The fake is installed by patching
`motor.motor_asyncio.AsyncIOMotorClient` BEFORE the application is imported.
Keep creating the client through `motor.motor_asyncio.AsyncIOMotorClient`
during refactoring and these tests keep working unchanged.
"""
import os
import sys
from pathlib import Path

import pytest

# Environment must be set before the app module is imported.
os.environ.setdefault("MONGO_URL", "mongodb://test-server")
os.environ.setdefault("DB_NAME", "ssms_test")
os.environ.setdefault("JWT_SECRET_KEY", "test-secret")
os.environ.setdefault("CORS_ORIGINS", "*")

# Faster bcrypt in tests only (4 rounds instead of 12); hashes stay valid bcrypt.
from passlib.handlers.bcrypt import bcrypt as _bcrypt_handler  # noqa: E402
_bcrypt_handler.default_rounds = 4

import motor.motor_asyncio  # noqa: E402
from mongomock_motor import AsyncMongoMockClient  # noqa: E402

_clients = []


class RecordingMockClient(AsyncMongoMockClient):
    """In-memory Mongo client that remembers every instance so tests can wipe it."""

    def __init__(self, *args, **kwargs):
        super().__init__()
        _clients.append(self)


motor.motor_asyncio.AsyncIOMotorClient = RecordingMockClient

BACKEND_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(BACKEND_DIR))

from fastapi.testclient import TestClient  # noqa: E402

import server  # noqa: E402  (entry point `server:app` must keep existing)

ADMIN = {"username": "admin123", "password": "password123"}
TEACHERS = {
    "t_sagnik": "Sagnik Sir",
    "t_nadeem": "Nadeem Sir",
    "t_prinshu": "Prinshu Sir",
    "t_abhishek": "Abhishek Sir",
}
TEACHER_PASSWORD = "pass123"


def _wipe_databases():
    for c in _clients:
        sync_client = c._AsyncMongoMockClient__client  # underlying mongomock.MongoClient
        for name in sync_client.list_database_names():
            sync_client.drop_database(name)


@pytest.fixture()
def client():
    """Fresh app + fresh in-memory database for every test (startup seeds demo data)."""
    _wipe_databases()
    with TestClient(server.app) as c:
        yield c
    _wipe_databases()


def login(client, username, password):
    return client.post("/api/auth/login", json={"username": username, "password": password})


def auth_headers(client, username, password):
    r = login(client, username, password)
    assert r.status_code == 200, r.text
    return {"Authorization": f"Bearer {r.json()['token']}"}


@pytest.fixture()
def admin(client):
    return auth_headers(client, ADMIN["username"], ADMIN["password"])


@pytest.fixture()
def sagnik(client):
    return auth_headers(client, "t_sagnik", TEACHER_PASSWORD)


@pytest.fixture()
def nadeem(client):
    return auth_headers(client, "t_nadeem", TEACHER_PASSWORD)
