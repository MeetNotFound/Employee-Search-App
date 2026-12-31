# Employee Directory Search System

An internal tool for searching and viewing employees. Built as part of the SDE assignment using **React + Vite** (frontend) and **Python + FastAPI** (backend) with **MySQL**.

- Search employees by **name** or **department**
- Debounced, race-safe search (no API call per keystroke)
- Explicit handling of loading / results / empty / error states
- Layered backend architecture: **Router → Service → Repository → Database**

---

## 1. Project Structure

```
.
├── backend/
│   ├── app/
│   │   ├── core/            # Config, database connection, error types
│   │   │   ├── config.py
│   │   │   ├── database.py
│   │   │   └── errors.py
│   │   ├── models/          # SQLAlchemy table definitions
│   │   │   └── employee.py
│   │   ├── schemas/         # Pydantic request/response contracts
│   │   │   └── employee.py
│   │   ├── repositories/    # All SQL lives here (data access layer)
│   │   │   └── employee_repository.py
│   │   ├── services/        # Business logic + validation
│   │   │   └── employee_service.py
│   │   ├── routers/         # HTTP layer only (thin handlers)
│   │   │   └── employees.py
│   │   └── main.py          # App wiring, CORS, exception handlers
│   ├── tests/               # Pytest API tests (run without MySQL)
│   ├── init_db.py           # Creates tables + seeds sample data
│   ├── requirements.txt
│   └── .env.example
│
├── frontend/
│   ├── src/
│   │   ├── api/             # Fetch wrapper (the only place that talks HTTP)
│   │   ├── hooks/           # useEmployeeSearch: debounce + state machine
│   │   ├── components/      # SearchBar, EmployeeCard, EmployeeList, ...
│   │   ├── styles/
│   │   ├── config.js        # Reads VITE_API_BASE_URL
│   │   ├── App.jsx
│   │   └── main.jsx
│   ├── .env.example
│   └── vite.config.js
│
└── README.md
```

### Request flow

```
Browser
  └─ SearchBar (dumb UI, calls onChange)
       └─ useEmployeeSearch (debounce 350ms, AbortController, state machine)
            └─ api/employeeApi.js (fetch + env-based base URL)
                 └─ GET /employees?search=rah&limit=20&offset=0
                      └─ Router (parse/validate HTTP params)
                           └─ Service (business rules, map DB errors → 503)
                                └─ Repository (SQL only)
                                     └─ MySQL (employees table)
```

---

## 2. Setup

### Prerequisites

- Python 3.11+
- Node.js 18+
- MySQL 8.x running locally (or any reachable MySQL instance)

### Database

```sql
CREATE DATABASE employee_directory
  CHARACTER SET utf8mb4
  COLLATE utf8mb4_0900_ai_ci;
```

> The `*_0900_ai_ci` collation is case-insensitive and accent-insensitive, so
> `LIKE` comparisons match `Rahul`, `rahul`, and `RAHUL` without wrapping
> columns in `LOWER()` (which would defeat the indexes).

### Backend

```bash
cd backend
python -m venv .venv && source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env                               # then edit credentials
python init_db.py                                  # create tables + seed 20 employees
uvicorn app.main:app --reload --port 8000
```

API docs: <http://localhost:8000/docs>

### Frontend

```bash
cd frontend
cp .env.example .env      # VITE_API_BASE_URL=http://localhost:8000
npm install
npm run dev
```

App: <http://localhost:5173>

### Tests

```bash
cd backend
python -m pytest tests -q
```

Tests run against an in-memory SQLite database via FastAPI dependency
overrides, so they need no MySQL server and never touch production data.

---

## 3. Environment Variables

| File | Variable | Purpose |
|---|---|---|
| `backend/.env` | `DATABASE_URL` | SQLAlchemy connection string (credentials live here, never in code) |
| `backend/.env` | `CORS_ORIGINS` | Allowed frontend origins (JSON list) |
| `backend/.env` | `DEFAULT_PAGE_SIZE` / `MAX_PAGE_SIZE` | Pagination bounds |
| `frontend/.env` | `VITE_API_BASE_URL` | Backend base URL, inlined by Vite at build time |

`.env` files are git-ignored; only `.env.example` (no secrets) is committed.

---

## 4. API Reference

### `GET /employees`

| Query param | Type | Default | Rules |
|---|---|---|---|
| `search` | string | *absent* | Optional. If present must be non-empty after trimming. Matches **name OR department** (case-insensitive substring). |
| `limit` | int | 20 | `1 ≤ limit ≤ 100` |
| `offset` | int | 0 | `≥ 0` |

**Success — 200**

```json
{
  "items": [
    {
      "id": 1,
      "name": "Rahul Sharma",
      "email": "rahul.sharma@company.com",
      "department": "Engineering",
      "designation": "Software Engineer",
      "date_of_joining": "2021-06-14"
    }
  ],
  "total": 3,
  "limit": 20,
  "offset": 0
}
```

`total` is the number of matches across all pages — the frontend uses it for pagination.

**Errors**

| Status | Code | When |
|---|---|---|
| 400 | `empty_search` | `?search=` or `?search=%20%20` (blank query) |
| 422 | — | Invalid params (`limit=0`, `offset=-1`, non-integer values) — FastAPI/Pydantic validation |
| 503 | `database_unavailable` | Connection/query failure inside MySQL (raw driver errors are never leaked) |
| 500 | `internal_error` | Unexpected exception (catch-all handler) |

### `GET /health`

Returns `{"status": "ok"}` — used for liveness checks.

---

## 5. Database Design (Backend Task 1)

### Schema

```sql
CREATE TABLE employees (
    id              INT AUTO_INCREMENT PRIMARY KEY,
    name            VARCHAR(100)  NOT NULL,
    email           VARCHAR(255)  NOT NULL UNIQUE,
    department      VARCHAR(100)  NOT NULL,
    designation     VARCHAR(100)  NOT NULL,
    date_of_joining DATE          NOT NULL,
    INDEX idx_employees_name       (name),
    INDEX idx_employees_department (department)
);
```

### Why MySQL?

- Assignment preference, and a natural fit for structured, relational, read-heavy data.
- Strong ecosystem on Windows/Linux, and `utf8mb4` handles international names.

### Why this connection approach (safe & scalable)?

1. **Connection pooling** — `create_engine(..., pool_size=5, max_overflow=10, pool_pre_ping=True, pool_recycle=1800)`:
   - Opening a MySQL connection is expensive (TCP + auth handshake). A pool reuses connections across requests instead of opening one per request.
   - `pool_pre_ping=True` validates a connection *before* use, so a stale connection (server restart, `wait_timeout`) never crashes a request — it is transparently replaced.
   - `pool_recycle=1800` retires connections older than 30 minutes, avoiding MySQL's `wait_timeout` kills.
2. **Secrets in environment variables** — credentials are read by `pydantic-settings` from `.env`, never hardcoded, so the same image/config works in dev, staging, and prod.
3. **One session per request** — FastAPI's `get_db()` dependency opens a session, yields it, and always closes it in `finally`. No session leaks, no cross-request state.
4. **ORM (SQLAlchemy 2.0)** — column types, constraints, and indexes are declared once in the model and DDL is generated from them; parameterized queries prevent SQL injection by construction.
5. **Migrations path** — `init_db.py` uses `create_all` for this assignment's scope; in production this maps to **Alembic** migrations so schema changes are versioned and reversible.

---

## 6. How Search Performance Is Optimized (Backend Task 2)

Conceptually, in layers:

1. **Push filtering to the database.** The `WHERE name LIKE ? OR department LIKE ?` runs in MySQL; only matching rows cross the wire. We never fetch the whole table and filter in Python.
2. **Column projection & pagination.** `SELECT` only the six needed columns, and always `LIMIT/OFFSET` (max 100 rows). The API can return 20 of 1,000,000 employees in constant-ish time. `total` comes from a cheap `COUNT(*)` over the same `WHERE` clause.
3. **Indexes on `name` and `department`.** B-tree indexes serve prefix matches (`Rah%`), sorting (`ORDER BY name`), and the department filter. This is the main index-friendly access path as data grows.
4. **Case-insensitivity without `LOWER()`.** The `utf8mb4_0900_ai_ci` collation makes `LIKE` case-insensitive natively, keeping columns sargable (index-usable). Wrapping in `LOWER(name) LIKE ...` would force a full scan.
5. **User input is escaped.** `%`, `_`, and `\` in the query are escaped so a search for `100%` matches literally instead of turning into a wildcard explosion.
6. **Deterministic ordering.** `ORDER BY name, id` guarantees stable pages (no duplicated/skipped rows while paging).

**Trade-off & upgrade path:** a substring match (`%rah%`) cannot use a B-tree index — that's a documented limitation of `LIKE`. At directory-scale data (thousands–hundreds of thousands of rows) with `LIMIT`, this is milliseconds. Beyond that, the repository layer is the single place to swap in a **MySQL `FULLTEXT` index** (`MATCH ... AGAINST` with `ngram` parser for substring behavior), or **prefix-only matching** (`LIKE 'rah%'`), or external search (Meilisearch/Elasticsearch) — no router/service/UI changes required.

**Frontend-side performance** is covered in Section 7: debouncing, request cancellation, and stale-response protection mean the browser only issues *one* request per settled query.

---

## 7. Frontend Design Decisions

### Task 1 — controlled API traffic

- **Debounce (350 ms)** in `useEmployeeSearch`: the query state updates instantly (input feels live), but a request is only fired after the user pauses. Typing `Rah` produces **1 request**, not 3.
- **AbortController**: every new request aborts the in-flight one, so a slow earlier response can never overwrite a newer one (race conditions eliminated), and the browser doesn't waste bandwidth on discarded results.
- **Reset to page 1** whenever the query changes.

### Task 2 — explicit API states

A single state machine in the hook:

| `status` | UI |
|---|---|
| `loading` (no previous results) | Spinner + "Loading employees..." |
| `loading` (previous results visible) | Keeps results on screen + subtle "Updating results..." hint — no layout flicker |
| `success` | `EmployeeList` |
| `empty` | "No employees found for *query*" |
| `error` | Friendly message + **Try again** button (re-runs the request) |

Errors surface the backend's `detail` message (e.g. 503 database message), never a raw stack trace.

### Task 3 — component structure

| Component | Responsibility | Knows about API? |
|---|---|---|
| `SearchBar` | Controlled input + clear button | ❌ only `onChange` prop |
| `EmployeeCard` | Renders one employee | ❌ pure props |
| `EmployeeList` | Maps employees → cards | ❌ pure props |
| `StatusStates` | Loading / empty / error visuals | ❌ |
| `Pagination` | Prev/Next + counts | ❌ |
| `useEmployeeSearch` (hook) | All API logic, debounce, state | ✅ |
| `App.jsx` | Wires hook to components | ❌ |

All fetching lives in `src/api/employeeApi.js` + the hook, so UI components stay presentational and testable.

### Task 4 — environment configuration

`src/config.js` reads `import.meta.env.VITE_API_BASE_URL` (defined in `.env`, git-ignored, with `.env.example` committed). The same build works against localhost, staging, or prod by changing one variable — no code edits, no hardcoded URLs.

---

## 8. Assignment Task Checklist

| Task | Where it lives |
|---|---|
| FE1 — no request per keystroke | `hooks/useEmployeeSearch.js` (debounce + abort) |
| FE2 — loading/results/empty/error | `hooks/useEmployeeSearch.js` + `components/StatusStates.jsx` |
| FE3 — reusable components, no API logic in UI | `components/*` (props only), logic in hook/api |
| FE4 — env-based API URL | `frontend/src/config.js`, `.env.example` |
| BE1 — MySQL design & safe connection | `models/employee.py`, `core/database.py`, Section 5 |
| BE2 — efficient search API | `repositories/employee_repository.py`, Section 6 |
| BE3 — validation & meaningful errors | `core/errors.py`, `main.py` handlers, Section 4 |
| BE4 — routers/services/repository | `routers/` → `services/` → `repositories/` |
| Submission — `.env.example`, no secrets | `backend/.env.example`, `frontend/.env.example` |
| Submission — tests | `backend/tests/` (10 tests) |

---

## 9. Compliance with "Disallowed" List

- ❌ **Hardcoded credentials/URLs** → all secrets in `.env` (git-ignored); URLs from env vars on both sides.
- ❌ **Uncontrolled API calls** → 350 ms debounce + `AbortController` + single request per settled query.
- ❌ **DB logic inside routes** → routers only parse HTTP params; SQL exists exclusively in `repositories/`.
- ❌ **Copy-paste code** → every layer has one purpose; the design decisions above explain the *why* behind each choice.
