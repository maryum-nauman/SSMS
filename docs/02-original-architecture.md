# SSMS — Original Architecture (Phase 1: System Understanding)

## 1. What the system does
School Scheduling Management System: an **admin** manages teachers and a 5-day × 8-period
timetable (create/edit/delete lessons, choose whether the break falls after period 3 or 4, load or
clear demo data). A **teacher** logs in and sees only their own timetable plus a change log;
cells changed in the last 24 h are highlighted.

## 2. Architectural style
- **Client–server, 3-tier**: React single-page app → JSON REST API (`/api/*`) → MongoDB.
- **Backend is a monolithic module** (*Transaction Script* style): each endpoint function does
  validation, authorization, business rules and database access itself; there is no service or
  repository layer.
- **Stateless token auth**: JWT (HS256, 7-day expiry) issued at login, sent as `Authorization: Bearer`.
- **Frontend is page-centric**: each page component fetches its own data with axios and keeps state
  in local `useState`; global state (token, user, theme) lives in `App` and is passed down as props.

```mermaid
flowchart LR
  subgraph Browser
    A[React 19 SPA<br/>CRA + craco, Tailwind, shadcn/ui]
  end
  subgraph "FastAPI process (server.py)"
    R[APIRouter /api] --> H[Endpoint functions<br/>auth · users · schedules · settings · changelogs · demo]
    H --> AU[JWT + bcrypt helpers]
    H --> SD[Demo-data seeder]
  end
  DB[(MongoDB<br/>users · schedules · settings · changelogs)]
  A -- "HTTP JSON + Bearer JWT" --> R
  H -- "Motor async driver (32 direct calls)" --> DB
  SD --> DB
```

## 3. Backend structure (single file `server.py`, 590 lines)

| Region | Lines | Contents |
|---|---|---|
| Config & connection | 16–31 | `.env` loading, Motor client, JWT secret, FastAPI app, router |
| Models | 36–98 | `User`, `UserCreate`, `UserLogin`, `TokenResponse`, `ScheduleEntry`, `ScheduleCreate`, `ScheduleUpdate`, `Settings`, `ChangeLog` |
| Security helpers | 102–136 | `hash_password`, `verify_password`, `create_token`, `get_current_user` (FastAPI dependency) |
| Seed data | 140–326 | admin + 4 teachers, settings, 77 timetable rows |
| Endpoints | 334–569 | 14 routes (table below) |
| Wiring | 572–590 | include router, CORS, logging, shutdown hook |

| Method & path | Auth | Purpose |
|---|---|---|
| POST `/api/auth/login` | — | username/password → `{token, user}` |
| GET `/api/auth/verify` | any | validate token |
| GET / POST `/api/users` | admin | list / create user |
| DELETE `/api/users/{id}` | admin | delete user + their schedules |
| GET `/api/schedules?teacher_id=` | any (teacher sees own only) | list entries |
| POST `/api/schedules` | admin | create entry (class/slot conflict check) |
| PUT `/api/schedules/{id}` | admin | update subject/class, writes change log |
| DELETE `/api/schedules/{id}` | admin | delete entry |
| GET `/api/settings/break-period` | public | read break setting |
| PUT `/api/settings/break-period?break_after=` | admin | set break after period 3 or 4 |
| GET `/api/changelogs?teacher_id=` | any (teacher sees own only) | recent changes, newest first |
| POST `/api/demo/load-schedules` · `/api/demo/clear-schedules` | admin | reset demo data |

**Data model (MongoDB, documents use a string UUID `id`, dates stored as ISO strings)**

```mermaid
erDiagram
  USERS ||--o{ SCHEDULES : teaches
  USERS ||--o{ CHANGELOGS : "is subject of"
  SCHEDULES ||--o{ CHANGELOGS : "history of"
  USERS { string id string username string name string role string password_hash string created_at }
  SCHEDULES { string id string teacher_id string teacher_name string day int period string subject string class_name string updated_at }
  CHANGELOGS { string id string schedule_id string teacher_id string teacher_name string day int period string old_value string new_value string changed_by string timestamp }
  SETTINGS { string id int break_after_period string updated_at }
```

## 4. Frontend structure

```mermaid
flowchart TD
  App["App.js<br/>token, user, darkMode, exhibitionMode<br/>ProtectedRoute (inner component)"]
  App --> Home[HomePage]
  App --> Login["LoginPage<br/>axios POST /auth/login"]
  App --> Admin["AdminDashboard (516 lines)<br/>10 useState · 11 axios calls"]
  App --> Teacher["TeacherDashboard<br/>3 axios calls"]
  Admin --> TG[TimetableGrid]
  Admin --> QR[QRCodeModal]
  Teacher --> TG
  Teacher --> CL[ChangeLogPanel]
  Teacher --> QR
  Admin -.-> UI[(shadcn/ui: 8 of 46 used)]
  Teacher -.-> UI
```

Routes: `/` Home · `/login` · `/admin` (role admin) · `/teacher` (role teacher). Token and user are
kept in `localStorage`.

## 5. Design patterns present
| Pattern | Where | Comment |
|---|---|---|
| **Dependency Injection** (FastAPI `Depends`) | `get_current_user` injected into endpoints | the only DI in the system — the DB is a global instead |
| **DTO / Data Transfer Object** | `UserCreate`, `ScheduleCreate`, `ScheduleUpdate`, `TokenResponse` | Pydantic request/response models |
| **Front Controller / Router** | `APIRouter(prefix="/api")`, React Router | |
| **Audit Log** | `ChangeLog` written on schedule update | logic embedded in the endpoint |
| **Composition / Container–Presentational (partial)** | `TimetableGrid`, `ChangeLogPanel` are presentational; dashboards are containers | dashboards also contain large presentational markup |
| **Missing:** Repository, Service Layer, Configuration object, API Client / Gateway, Context Provider | | introduced in Phase 3 |
