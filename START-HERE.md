# SSMS re-engineering — Day 1 kit

Unzip this into the ROOT of your SSMS fork (it only adds new files; nothing is overwritten):

    backend/tests/            46 characterization tests (pytest)
    backend/requirements-dev.txt   minimal runtime deps + test tools
    backend/pytest.ini
    docs/00-baseline-metrics.md    BEFORE metrics (fill AFTER later)
    docs/01-defect-catalogue.md    Phase 2: 21 defects + 6 bugs, with evidence and fix plan
    docs/02-original-architecture.md  Phase 1: style, modules, endpoints, ER + component diagrams (Mermaid)
    metrics/measure.sh        re-run all metrics after refactoring

Run the tests (no MongoDB needed - they use an in-memory fake):

    cd backend
    python -m venv venv && venv\Scripts\activate      (Mac/Linux: source venv/bin/activate)
    pip install -r requirements-dev.txt
    pytest -q          ->  46 passed  (takes ~75 s; bcrypt hashing is slow on purpose)

Rule for refactoring: run `pytest -q` after EVERY step. If a test goes red, behaviour changed - undo.
Keep `backend/server.py` exporting `app` (e.g. `from app.main import app`) and keep creating the
Mongo client via `motor.motor_asyncio.AsyncIOMotorClient`; then the tests need no changes.

Alternative: `git am 0001-*.patch` on your `refactor` branch applies the same files as one commit.
