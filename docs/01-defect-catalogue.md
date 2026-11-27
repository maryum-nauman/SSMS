# SSMS — Design Defect Catalogue (Phase 2)

Every defect below was verified on tag `original-baseline`. For each: **where**, **evidence**,
**which smell / principle it violates**, **impact on quality attributes**, and **the planned
re-engineering** (Phase 3). Line numbers refer to the baseline files.

Severity: **High** = blocks maintainability/testability or is a security risk · **Medium** = clear
smell with real cost · **Low** = hygiene.

Defects marked 🐞 are *behavioural bugs* found while writing the characterization tests. Because the
project goal is to improve structure **without changing external behaviour**, the refactoring keeps
them as-is (the tests pin them). They are listed as recommendations in the report.

---

## Summary

| ID | Defect | Smell / principle | Severity |
|---|---|---|---|
| B1 | `server.py` is a 590-line God Module | Large Class / Divergent Change · SRP | High |
| B2 | Route handlers talk to MongoDB directly (32 call sites) | No layering · DIP, Separation of Concerns | High |
| B3 | Admin authorization check copy-pasted 9× | Duplicated Code · DRY | Medium |
| B4 | Datetime ⇄ string conversion repeated 17× | Duplicated Code / Primitive Obsession | Medium |
| B5 | `update_schedule` does four jobs (CC = 13) | Long Method · SRP | Medium |
| B6 | 187 lines of hard-coded seed data + demo passwords in production module | Mixing concerns · hard-coded credentials | High |
| B7 | Secrets committed; insecure defaults (JWT fallback, CORS `*` + credentials) | Security smell · configuration in code | High |
| B8 | Broad `except Exception` hides real errors | Swallowed exception | Medium |
| B9 | Magic strings & unvalidated primitives (`'admin'`, `'Monday'`, period ints) | Primitive Obsession / Magic Values | Medium |
| B10 | Deprecated `@app.on_event`; logger defined *after* it is used | Obsolete API · temporal coupling | Low |
| B11 | GET `/settings/break-period` writes to the database | Command–Query Separation violation | Low |
| B12 | Bloated, duplicated dependencies (two JWT libraries, 11 unused packages) | Dead dependencies | Low |
| B13 | No automated tests | Testability | High |
| F1 | `AdminDashboard.js` God Component (494-line function, 11 API calls) | Large Class · SRP | High |
| F2 | No API client layer: URL ×3, auth header ×12 | Shotgun Surgery · DRY | High |
| F3 | Header/navigation duplicated between dashboards (7.1% clones) | Duplicated Code | Medium |
| F4 | Prop drilling of 6 props into each dashboard | Long Parameter List · tight coupling | Medium |
| F5 | `ProtectedRoute` defined inside `App` and duplicated per route | Nested component definition · duplication | Low |
| F6 | 38 of 46 UI components + 32 of 51 npm deps unused (2,475 dead lines) | Dead Code / Speculative Generality | Medium |
| F7 | Vendor editor plugins and env flags shipped with the app | Tooling coupled to product | Low |
| F8 | `DAYS`/`PERIODS` duplicated; `prompt()` used for data entry | Duplicated constants · poor UX abstraction | Low |
| 🐞1–6 | Behavioural bugs (double-booking, update conflicts, validation, cascade, error message) | — | Report only |

---

## Backend

### B1 — God Module: `server.py` does everything (High)
**Evidence.** One 590-line file contains configuration and DB connection (L16–28), 9 Pydantic
models (L36–98), password/JWT helpers (L102–136), demo-data seeding (L140–326), 14 endpoints
(L334–569), CORS and logging setup (L574–590). Maintainability Index of the file: **34.6**.

**Violates.** Single Responsibility Principle; *Divergent Change* smell — the file changes for
security reasons, schema reasons, seed-data reasons and routing reasons.

**Impact.** Maintainability, analysability, team parallelism (two people cannot work on it without
conflicts), testability (importing anything imports the DB connection).

**Re-engineering.** *Extract Module* into a package:
```
backend/app/
  config.py            settings from environment
  database.py          Mongo client + get_db dependency
  models/              user.py, schedule.py, settings.py, changelog.py
  repositories/        user_repo.py, schedule_repo.py, settings_repo.py, changelog_repo.py
  services/            auth_service.py, schedule_service.py
  routers/             auth.py, users.py, schedules.py, settings.py, changelogs.py, demo.py
  seed/demo_data.py    seed data + loader
  main.py              create_app(): wiring, CORS, lifespan
backend/server.py      `from app.main import app`  (keeps the uvicorn entry point)
```

### B2 — No data-access layer (High)
**Evidence.** **32** `await db.<collection>...` calls are spread through route handlers and helpers,
e.g. `create_schedule` (L426–439) queries for conflicts and inserts directly.

**Violates.** Dependency Inversion (high-level policy depends on the Mongo driver), Separation of
Concerns. Business rules (conflict detection, cascade deletes) are hidden inside HTTP handlers.

**Impact.** Changing database or schema means editing every endpoint; rules cannot be unit-tested
without HTTP.

**Re-engineering.** *Introduce Repository* per collection and a *Service Layer* holding the rules;
routers only translate HTTP ⇄ service calls. Inject via FastAPI `Depends`.

### B3 — Authorization check duplicated 9× (Medium)
**Evidence.** Lines 357, 368, 391, 422, 444, 486, 512, 548, 563:
```python
if current_user.role != 'admin':
    raise HTTPException(status_code=403, detail="Admin access required")
```
**Violates.** DRY; a security rule implemented by copy-paste — a new endpoint that forgets it is open.

**Re-engineering.** *Extract Function* into a dependency `require_admin = Depends(...)` used as
`current_user: User = Depends(require_admin)`.

### B4 — Serialisation logic repeated 17× (Medium)
**Evidence.** `isoformat()` / `fromisoformat()` appear 17 times (L130, 150, 173, 186, 325, 342, 363,
383, 416, 437, 470, 474, 480, 502, 506, 520, 539), e.g.
```python
if isinstance(user_doc.get('created_at'), str):
    user_doc['created_at'] = datetime.fromisoformat(user_doc['created_at'])
```
**Violates.** DRY; *Primitive Obsession* (dates stored as strings and converted by hand everywhere).

**Re-engineering.** Do conversion once at the persistence boundary (repository `to_document()` /
`from_document()` helpers). Storage format stays ISO strings, so data and API are unchanged.

### B5 — Long Method: `update_schedule` (Medium)
**Evidence.** L443–482, cyclomatic complexity **13 (grade C)** — the highest in the system. It checks
permission, loads the entry, diffs old/new values, builds and stores a change log, applies the
update, reloads and re-parses dates.

**Violates.** SRP at function level; *Long Method*.

**Re-engineering.** *Extract Method*: `ScheduleService.update()` → `_detect_changes()`,
`_record_change()`, `repo.update()`. Permission moves to `require_admin` (B3).

### B6 — Seed data and demo credentials inside the production module (High)
**Evidence.** `init_demo_data` + `load_demo_schedules` (L140–326, **187 lines, 32% of the file**)
hard-code 77 timetable rows and plain-text passwords (`"password123"`, `"pass123"`).

**Violates.** Separation of Concerns; hard-coded credentials.

**Re-engineering.** *Move* to `app/seed/demo_data.py`; read demo passwords from settings with the
current values as defaults (behaviour unchanged, but configurable).

### B7 — Secrets committed and insecure defaults (High)
**Evidence.**
- `backend/.env` and `.env.backup` are committed with `JWT_SECRET_KEY="school-schedule-secret-key-2025"`;
  `.gitignore` has an "Environment files" heading but no `.env` entry.
- `SECRET_KEY = os.environ.get('JWT_SECRET_KEY', 'your-secret-key-change-in-production')` (L27) —
  a missing variable silently falls back to a public key.
- CORS: `allow_origins=['*']` together with `allow_credentials=True` (L574–580).

**Impact.** Security, configurability.

**Re-engineering.** Central `Settings` class (pydantic-settings style) in `config.py`; add `.env` to
`.gitignore` and ship `.env.example`; log a warning when the default secret is used.

### B8 — Broad exception swallows the real error (Medium)
**Evidence.** `get_current_user` (L117–136) raises `HTTPException(401, "User not found")` inside a
`try` whose `except Exception` converts it into `"Invalid token"`. Pinned by
`test_token_of_deleted_user_reports_invalid_token`.

**Violates.** "Catch specific exceptions"; makes debugging harder.

**Re-engineering.** Catch only `jwt.PyJWTError`. *(Changing the message would change behaviour —
keep the message, fix the structure; note the bug in the report.)*

### B9 — Magic strings and unvalidated primitives (Medium)
**Evidence.** Roles `'admin'`/`'teacher'` appear as string literals 16 times; day names and period
numbers are plain `str`/`int`; settings id `"break_settings"` repeated. The API accepts
`role="superuser"`, `day="Funday"`, `period=42` (pinned by tests).

**Violates.** *Primitive Obsession*, *Magic Values*.

**Re-engineering.** `class Role(str, Enum)`, constants `DAYS`, `PERIODS`, `BREAK_SETTINGS_ID`.
Keep acceptance identical for now (validation tightening = recommended bug-fix, 🐞3).

### B10 — Obsolete API and temporal coupling (Low)
**Evidence.** `@app.on_event("startup"/"shutdown")` (L328, L588) — deprecated (pytest prints the
deprecation warning). `logger` is used at L153 but only defined at L586; it works only because the
function runs after the module finishes loading.

**Re-engineering.** FastAPI `lifespan` context manager; define logger at the top of each module.

### B11 — Query with side effects (Low)
**Evidence.** `GET /api/settings/break-period` inserts a document if none exists (L497–508).

**Violates.** Command–Query Separation; GET should be safe.

**Re-engineering.** Ensure the settings document exists during startup seeding; the GET just reads
(returns the same default if missing — same response).

### B12 — Dependency bloat (Low)
**Evidence.** `requirements.txt` pins 76 packages; 11 top-level ones are never imported (boto3,
pandas, numpy, black, mypy, flake8, pytest, jq, s5cmd, requests-oauthlib, python-jose). Two JWT
libraries (`PyJWT` used, `python-jose` unused). `passlib` is unmaintained and logs
"(trapped) error reading bcrypt version" at runtime.

**Re-engineering.** Split `requirements.txt` (runtime, 12 packages) and `requirements-dev.txt`.

### B13 — No tests (High)
**Evidence.** No test files in the repository.

**Re-engineering.** 46 characterization tests (`backend/tests/`) written **before** refactoring,
all passing on the baseline. They are the safety net proving behaviour is preserved.

---

## Frontend

### F1 — God Component: `AdminDashboard.js` (High)
**Evidence.** 516 lines; the component function itself is **494 lines**, Σ complexity **57**,
**10 `useState`**, **11 axios calls**, 9 event handlers, and JSX for header, three tabs
(timetable, teachers, settings), two dialogs and a QR modal.

**Violates.** SRP; *Large Class*; mixes data fetching, state, business rules and presentation.

**Re-engineering.** *Extract Component* + *Extract Hook*:
`useAdminData()` (fetch + mutations), `<DashboardHeader/>`, `<ScheduleTab/>`, `<TeachersTab/>`,
`<SettingsTab/>`, `<AddTeacherDialog/>`, `<EditScheduleDialog/>`. Target: no file > 150 lines.

### F2 — No API client layer → Shotgun Surgery (High)
**Evidence.** `const BACKEND_URL = process.env.REACT_APP_BACKEND_URL` re-declared in 3 pages;
`headers: { Authorization: \`Bearer ${token}\` }` written by hand **12 times**; error-to-toast
handling repeated in every handler.

**Impact.** Changing auth (e.g. cookie, refresh tokens) or the base URL requires editing every page.

**Re-engineering.** `src/api/client.js` — one axios instance with `baseURL` and a request interceptor
that adds the token; `src/api/{auth,users,schedules,settings,changelogs}.js` expose named
functions (`schedulesApi.update(id, data)`).

### F3 — Duplicated header/navigation markup (Medium)
**Evidence.** jscpd: **11 clones, 99 duplicated lines (7.1%)**; largest are the header block
(AdminDashboard L222–249 ≈ TeacherDashboard L81–117) and footer (L508–516 ≈ L167–175).

**Re-engineering.** *Extract Component* `<DashboardHeader title user onLogout …/>` and
`<DashboardLayout/>`.

### F4 — Prop drilling / Long Parameter List (Medium)
**Evidence.** Both dashboards take `{ user, token, onLogout, exhibitionMode, darkMode, setDarkMode }`.

**Re-engineering.** `AuthContext` (user, token, login, logout) and `ThemeContext`
(darkMode, exhibitionMode); dashboards take no props.

### F5 — `ProtectedRoute` defined inside `App` (Low)
**Evidence.** `App.js` L47 defines a component inside a component (re-created every render, which
remounts its children); the two protected route blocks are near-identical (jscpd clone L86–96 ≈ L101–111).

**Re-engineering.** Move to `src/routes/ProtectedRoute.js`, reading auth from `AuthContext`.

### F6 — Dead code and dependencies (Medium)
**Evidence.** Only **8 of 46** `components/ui/*` files are reachable from the app (button, dialog,
input, label, select, sonner, switch, tabs) → **38 files / 2,475 lines unused**. **32 of 51** npm
dependencies are not imported by any live file (e.g. `qrcode.react` — the "QR login" only shows an
icon — `react-day-picker`, `embla-carousel-react`, `cmdk`, `vaul`, `zod`, 22 Radix packages).

**Violates.** *Dead Code*, *Speculative Generality*. Bigger install, slower builds, larger attack surface.

**Re-engineering.** Delete unused files and packages; verify `yarn build` and every screen.

### F7 — Vendor tooling coupled to the product (Low)
**Evidence.** `craco.config.js` conditionally loads 1,950 lines of Emergent "visual edits" and
health-check plugins; `.env` ships `REACT_APP_ENABLE_VISUAL_EDITS=true` and
`WDS_SOCKET_PORT=443`, which breaks live reload on a normal machine.

**Re-engineering.** Remove plugins and flags (or move behind a dev-only config); keep the `@` alias.

### F8 — Duplicated constants and `prompt()` input (Low)
**Evidence.** `DAYS`/`PERIODS` declared in both `AdminDashboard.js` (L18–19) and `TimetableGrid.js`
(L1–2). Adding a timetable entry uses two browser `prompt()` calls (AdminDashboard L138–139).

**Re-engineering.** `src/constants/timetable.js`. (Replacing `prompt()` with a dialog changes the UI,
so list it as a recommended improvement unless you choose to do it as a visible enhancement.)

---

## 🐞 Behavioural bugs found (kept unchanged by the refactoring, pinned by tests)

| # | Bug | Test that pins it |
|---|---|---|
| 1 | Teacher double-booking is **not** detected — README claims it is; conflict check only uses (day, period, class) | `test_teacher_double_booking_is_NOT_detected` |
| 2 | Editing an entry never checks conflicts | `test_update_does_not_check_conflicts` |
| 3 | No validation of day, period range or role | `test_out_of_range_period_and_bad_day_are_accepted`, `test_create_user_accepts_any_role_string` |
| 4 | Deleting a teacher leaves orphan change-logs | `test_delete_user_keeps_their_changelogs` |
| 5 | Deleted user's token reports "Invalid token" instead of "User not found" | `test_token_of_deleted_user_reports_invalid_token` |
| 6 | Client sends `teacher_name` with each schedule (denormalised; can disagree with the user record) | — |
