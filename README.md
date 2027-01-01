# Job Search Agent

A local, single-user personal background management project developed through
guided implementation. The backend includes Project validation, confirmed manual
project storage, history lookup, and HTTP endpoints for health, project
creation, retrieval, listing, updates, and deletion.
See [PLAN.md](PLAN.md) for verified progress and
[CONTRIBUTIONS.md](CONTRIBUTIONS.md) for dated personal contributions.

## Layout

```text
frontend/               React page, styles, and Vite build setup
backend/
  app/
    main.py             FastAPI app with health and project routes
    project.py          Project input model and validation
    project_store.py    Create, retrieve, update, and delete stored projects
    project_history.py  Build field changes and query saved history
    schema.sql          Define the SQLite project and history tables
    paths.py            Project-root and learning-database paths
  tests/
    test_api.py         HTTP checks for health and project routes
    test_project.py     Project acceptance checks
    test_project_history.py  Field comparison checks
    test_project_update.py   SQLite update and rollback checks
    test_project_delete.py   SQLite deletion, history retention, and rollback checks
  examples/
    demo_project.py     Fictional in-memory model examples
    learn_sqlite.py     Create the practice projects table
    insert_sqlite.py    Insert one fictional record
    read_sqlite.py      Query a practice record by ID
    demo_read_project.py  Call the query from another module
    add_description.py  Add the practice description column if absent
  requirements.txt      Direct backend dependency specification
  requirements-test.txt Backend and test dependencies
data/                   Retained local data; ignored by Git
AGENTS.md               Collaboration and teaching instructions
PLAN.md                 Project scope, verified progress, and next step
CONTRIBUTIONS.md         Dated user contributions and evidence
```

The existing `.venv` and environment configuration remain at the project root.
Dependencies were not installed or changed during directory organization.

## Run the Frontend

From the project root in PowerShell, install the locked dependencies and start
the development server:

```powershell
npm.cmd --prefix frontend ci
npm.cmd --prefix frontend run dev
```

Open the local URL printed by Vite. Start FastAPI on port 8000 in a separate
terminal using the command below. Vite forwards the browser's
`GET /api/projects` request to FastAPI's `GET /projects`. The saved-project
area shows the stored projects, an empty message, or a request error. Review
the draft, click Save project, and confirm to write to the local database.
After a successful save the form resets and the list reloads. Press Ctrl+C in either terminal
to stop that server. Run `npm.cmd --prefix frontend run build` from the root to
check TypeScript and build the static files.

## Run the Backend from the Project Root

Working directory: `E:\桌面\job-search`. Use the existing virtual environment and
module names so package imports resolve consistently:

Start the development server in PowerShell:

```powershell
.\.venv\Scripts\python.exe -B -m uvicorn backend.app.main:app --host 127.0.0.1 --port 8000
```

From a second PowerShell window, run:

```powershell
(Invoke-WebRequest -Uri 'http://127.0.0.1:8000/health').Content
```

The expected response is HTTP 200 with `{"status":"ok"}`. Press Ctrl+C in the
server window to stop it.

Run the model and API tests with the test dependencies available:

```powershell
.\.venv\Scripts\python.exe -B -m unittest -v
```

The `POST /projects` request contains `confirmed` and `project` keys. Set
`confirmed` to the JSON boolean `true` after reviewing the project. The
`project` value contains the Project model fields. A successful save returns
HTTP 201 and `{"project_id": 1}` for the first project in an empty database.
The API tests send fictional projects to a temporary database.

`GET /projects/{project_id}` returns HTTP 200 with the project's fields,
ordered contributions and technologies, project ID, and timestamps. An unknown
ID returns HTTP 404 with `{"detail":"Project not found."}`.

`GET /projects` returns HTTP 200 and a JSON array of stored projects in
ascending project ID order. Each item has the same fields as the single-project
response. An empty database returns `[]`.

`PUT /projects/{project_id}` uses the same `confirmed` and `project` request
keys as creation. Send the complete desired project content. The backend
manages the ID and timestamps. HTTP 200 returns `{"project_id": 1, "changed": true}`
after a committed update. Identical content returns `"changed": false` and
preserves the timestamp and history. Unknown project IDs return 404, invalid
or unconfirmed input returns 422, and a SQLite failure returns 500.

`DELETE /projects/{project_id}?confirmed=true` deletes the current project
and its contribution and technology rows, then retains its history under the
original ID. A committed deletion returns HTTP 204 with an empty response body.
A missing project returns 404, including a repeated deletion. A missing or
invalid confirmation returns 422. A SQLite failure returns 500.

Run the SQLite learning examples with:

```powershell
.\.venv\Scripts\python.exe -B -m backend.examples.read_sqlite
.\.venv\Scripts\python.exe -B -m backend.examples.demo_read_project
.\.venv\Scripts\python.exe -B -m backend.examples.add_description
```

The query examples read the saved fictional project. The column-addition example prints all three
practice columns and skips adding the column when it already exists.

The in-memory model demonstration is available with
`python -m backend.examples.demo_project` using the same interpreter.

`backend/app/paths.py` derives the learning database path from the code location,
so database operations keep using root `data/p2_learning.sqlite3` even if the
process working directory changes after importing the package. The learning
database is separate from preserved old data and is not the application's formal
background database.

The insertion example is an explicit write exercise:
`python -m backend.examples.insert_sqlite` adds another fictional row each time
it is executed. It does not implement duplicate prevention or formal history.
