# SSMS — Baseline Metrics (BEFORE re-engineering)

Measured on git tag `original-baseline` (commit `6fb51d8`).
Re-run after refactoring with `bash metrics/measure.sh` and fill the "After" column in the report.

## Scope

| Part | Files | Lines | Counted in analysis? |
|---|---|---|---|
| Backend `server.py` | 1 | 590 | Yes |
| Frontend app code (App, 4 pages, 3 components) | 8 | 1,376 | Yes |
| Generated shadcn/ui library (`components/ui/`) | 46 | 2,862 | No — third-party scaffold (but see defect F6: 38 of 46 unused) |
| Emergent editor plugins (`frontend/plugins/`) | 4 | 1,950 | No — dev tooling (see defect F7) |

## Backend — `server.py` (radon 6.0.1)

| Metric | Value | Notes |
|---|---|---|
| LOC / SLOC / LLOC | 590 / 465 / 379 | everything in one module |
| Blocks analysed | 31 (22 functions, 9 classes) | |
| Average cyclomatic complexity | 2.77 (A) | |
| Highest CC | `update_schedule` = **13 (C)** | change-detection + logging + persistence in one function |
| Other CC ≥ 6 | `get_current_user` 6, `init_demo_data` 6, `login` 6 | |
| Maintainability Index (file) | **34.63** | single 590-line file drags MI down |
| Halstead volume / effort / est. bugs | 710 / 4,198 / 0.24 | |
| Direct `await db.` calls inside route/helpers | **32** | no repository layer |
| Repeated admin-role check | **9×** (lines 357, 368, 391, 422, 444, 486, 512, 548, 563) | |
| Repeated datetime ⇄ ISO-string conversion | **17×** | |
| Exact clones (jscpd, ≥4 lines) | 3 clones, 16 lines (2.7%) | short idioms repeated, so % understates it |
| Runtime packages in requirements.txt | 76 | 11 top-level packages never imported (boto3, pandas, numpy, black, mypy, flake8, pytest, jq, s5cmd, requests-oauthlib, python-jose) |
| Automated tests | **0** | (46 characterization tests added by us — all pass on baseline) |

## Frontend — app code (ESLint `complexity`, jscpd 4)

| File | Lines | Longest function (lines) | Σ CC | useState | axios calls | manual `Authorization` headers |
|---|---|---|---|---|---|---|
| `pages/AdminDashboard.js` | **516** | **494** | **57** | 10 | **11** | **10** |
| `pages/TeacherDashboard.js` | 175 | 160 | 15 | 6 | 3 | 2 |
| `pages/LoginPage.js` | 151 | 137 | 9 | 3 | 1 | 0 |
| `pages/HomePage.js` | 148 | 141 | 8 | 0 | 0 | 0 |
| `components/TimetableGrid.js` | 134 | 129 | 30 (max 11) | 0 | 0 | 0 |
| `App.js` | 118 | 107 | 15 | 4 | 0 | 0 |
| `components/ChangeLogPanel.js` | 79 | 75 | 10 | 0 | 0 | 0 |
| `components/QRCodeModal.js` | 55 | 50 | 1 | 0 | 0 | 0 |
| **Total** | **1,376** | | **145** | 23 | 15 | 12 |

| Metric | Value |
|---|---|
| Duplicated code (jscpd, ≥4 lines) | **11 clones, 99 lines (7.1% of JS; 5.9% incl. CSS)** — mostly the header/nav duplicated between Admin and Teacher dashboards, and the two protected routes in `App.js` |
| `BACKEND_URL`/`API` constant re-declared | 3 files |
| `DAYS` / `PERIODS` constants duplicated | 2 files (`AdminDashboard.js`, `TimetableGrid.js`) |
| Props drilled into each dashboard | 6 (`user, token, onLogout, exhibitionMode, darkMode, setDarkMode`) |
| shadcn/ui components shipped / actually reachable | 46 / **8** → 38 unused files, **2,475 dead lines** |
| npm dependencies / not imported by any live file | 51 / **32** |
| Automated tests | 0 |
