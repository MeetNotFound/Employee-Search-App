# Employee Directory Search System

A small internal tool to search and view employees by **name** or **department**.

- **Frontend:** React + Vite
- **Backend:** Python + FastAPI
- **Database:** MySQL

---

## Project Structure

```
backend/
  app/
    database.py                    # MySQL connection + session
    models.py                      # employees table
    routers/employees.py           # HTTP layer (GET /employees)
    services/employee_service.py   # validation + business rules
    repositories/employee_repository.py  # SQL queries
    main.py                        # app setup, CORS, error handlers
  init_db.py                       # creates table + seeds sample data
  requirements.txt
  .env.example

frontend/
  src/
    api/employeeApi.js             # fetch calls (uses env variable)
    hooks/useEmployeeSearch.js     # debounce + API states
    components/
      SearchBar.jsx
      EmployeeCard.jsx
      EmployeeList.jsx
    App.jsx
  .env.example
```

**Request flow:** `SearchBar` → `useEmployeeSearch` hook → `employeeApi.js` →
`GET /employees` → router → service → repository → MySQL.

Each layer has one job: components only render, the hook only manages API state,
the router only handles HTTP, the service only does validation/rules, and the
repository is the only place with SQL.

---

## Setup

### 1. Database (MySQL)

```sql
CREATE DATABASE employee_directory;
```

The database is created with the default `utf8mb4` charset. Its default
collation (`utf8mb4_0900_ai_ci`) is case-insensitive, so `LIKE` searches match
`Rahul` / `rahul` / `RAHUL` without wrapping columns in `LOWER()` — which keeps
the indexes on `name` and `department` usable.

### 2. Backend

```bash
cd backend
pip install -r requirements.txt
copy .env.example .env        # then put your real MySQL password in it
python init_db.py             # creates the table and seeds 12 employees
uvicorn app.main:app --reload --port 8000
```

Interactive API docs: <http://localhost:8000/docs>

### 3. Frontend

```bash
cd frontend
copy .env.example .env        # VITE_API_BASE_URL=http://localhost:8000
npm install
npm run dev
```

Open <http://localhost:5173>.

---

## Environment Variables

| File | Variable | Purpose |
|---|---|---|
| `backend/.env` | `DATABASE_URL` | MySQL connection string (credentials) |
| `backend/.env` | `CORS_ORIGINS` | Allowed frontend origin(s), comma-separated |
| `frontend/.env` | `VITE_API_BASE_URL` | Backend base URL |

`.env` files are git-ignored; only `.env.example` (no secrets) is committed.

---

## API

### `GET /employees?search=rahul`

| Param | Rules |
|---|---|
| `search` | Optional. If provided it must not be blank. Matches **name OR department** (case-insensitive substring). Max 100 characters. |

**Success (200):**

```json
[
  {
    "id": 1,
    "name": "Rahul Sharma",
    "email": "rahul.sharma@company.com",
    "department": "Engineering",
    "designation": "Software Engineer",
    "date_of_joining": "2021-06-14"
  }
]
```

**Errors:**

| Status | When |
|---|---|
| 400 | Blank search query (`?search=` or `?search=%20`) |
| 422 | Invalid parameter (e.g. `search` longer than 100 chars) |
| 503 | Database unreachable (friendly message, no raw errors leaked) |

---

## Database Choice

**MySQL** — it's the assignment's preference and a good fit for structured,
relational employee data.

Connection approach (`backend/app/database.py`):

- **Connection pooling** (`create_engine`) — connections are reused across
  requests instead of opening a new one every time (opening a MySQL connection
  costs a TCP handshake + authentication).
- **`pool_pre_ping=True`** — a connection is checked before use, so an idle
  connection killed by MySQL never breaks a request; it is replaced silently.
- **`pool_recycle=1800`** — connections older than 30 minutes are retired
  before MySQL's idle timeout can kill them.
- **One session per request** — `get_db()` opens a session, gives it to the
  request, and always closes it in `finally`. No leaked connections.
- **Credentials from `.env`** — never hardcoded; same code runs in any
  environment with only an env-var change.
- **Schema from the model** (`app/models.py`): `employees` table with indexes on
  `name` and `department`, unique `email`, and `NOT NULL` on every column, so
  invalid rows are rejected by the database itself.

---

## How Search Performance Is Optimized

1. **Filtering happens in MySQL, not in Python** — `WHERE name LIKE ? OR
   department LIKE ?` runs in the database; only matching rows are sent over
   the network.
2. **Indexes** on `name` and `department` — the two searched columns. Prefix
   matches (`Rah%`) and the `ORDER BY name` sort use the index instead of
   scanning the table.
3. **Case-insensitive collation instead of `LOWER(name)`** — the table's
   `utf8mb4_0900_ai_ci` collation makes `LIKE` case-insensitive for free.
   Writing `LOWER(name) LIKE ...` would compute a value per row and throw the
   index away.
4. **Escaped user input** — `%`, `_`, and `\` in the query are escaped, so a
   search for `100%` matches literally and can't trigger a wildcard scan.
5. **Stable ordering** (`ORDER BY name, id`) — results never shift between
   requests.
6. **Frontend debouncing (350 ms)** — typing "Rah" sends **one** request, not
   three; an `AbortController` cancels any still-running older request so a
   slow response can never overwrite a newer one.

**Known trade-off:** a substring match (`%rah%`) in the middle of a word cannot
use a B-tree index — MySQL checks each row. At directory scale (thousands of
rows) with indexed columns this is still fast. If the table grew to millions of
rows, the upgrade path is a MySQL `FULLTEXT` index or an external search
service — and because all SQL lives in `employee_repository.py`, only that one
file would change.

---

## Assignment Requirements Checklist

| Requirement | Where |
|---|---|
| FE: no API call per keystroke | `hooks/useEmployeeSearch.js` (350ms debounce) |
| FE: loading / results / empty / error states | `hooks/useEmployeeSearch.js` + `App.jsx` |
| FE: reusable SearchBar, EmployeeCard, EmployeeList | `components/` (props only, no API logic) |
| FE: API URL from environment variable | `frontend/.env` → `employeeApi.js` |
| BE: MySQL `employees` table + safe connection | `models.py`, `database.py` |
| BE: `GET /employees?search=` on name or department | `routers/` → `services/` → `repositories/` |
| BE: validation + proper status codes | `main.py` handlers, `Query` constraints |
| BE: routers / services / repository structure | `app/routers`, `app/services`, `app/repositories` |
| No hardcoded credentials or URLs | `.env` (git-ignored) + `.env.example` |
