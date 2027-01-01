# Personal Contribution Log

Started: 2026-11-19 (America/Toronto)

This log records the user's actual contributions to Job Search Agent and preserves evidence for future resume writing and interviews. PLAN.md tracks overall feature progress; this file tracks the user's role in that progress.

## Maintenance Rules

- Update during development sessions after meaningful user work, design decisions, or verification. Group related work under its actual date in America/Toronto; this is not an unattended background process.
- Record the user's actions, AI assistance, observed results, and supporting files or verification separately. Writing from a supplied example is guided implementation; do not describe it as independent design or implementation.
- Distinguish learning exercises, implemented application features, proposed work, and withdrawn changes. A test executed by the agent is agent verification, not a user-written or user-run test.
- Record pending work as pending. Use only supported dates and measurements; never invent ownership, performance improvements, user counts, or completion claims.
- Draft resume wording from verified work at the appropriate scope. Retain the detailed evidence here even when later resume wording is shorter.
- Earlier work may be added when dates and personal responsibility can be established. Do not infer personal authorship from a Git commit alone.

## 2026-11-19

### Selected the project identity scheme

- **User contribution:** Chose SQLite autoincrement integer project IDs after discussing the integer and UUID alternatives. Also requested a slower, participatory workflow and withdrawal of the prematurely completed P2 implementation.
- **AI assistance:** Explained the options, carried out the requested rollback, and updated the project guidance.
- **Result:** The integer ID decision is retained. The project proceeds through small user-written exercises before rebuilding formal storage.
- **Evidence:** The development conversation and the confirmed decisions/guided restart in [PLAN.md](PLAN.md); the learning workflow in [AGENTS.md](AGENTS.md).

### Wrote the SQLite connection and table-creation exercises (P2.1/P2.2)

- **User contribution:** Created [learn_sqlite.py](backend/examples/learn_sqlite.py) from the guided example, reported successful connection/closure, and added the supplied SQL to create a practice projects table. Practiced opening/closing a database connection and defining columns with an automatic integer primary key and a required text value.
- **AI assistance:** Supplied and explained the small Python/SQL examples. Inspected the user's script, reran the initial connection example, and checked the saved schema through a separate read-only connection.
- **Verified result:** data/p2_learning.sqlite3 contains projects(id INTEGER PRIMARY KEY AUTOINCREMENT, name TEXT NOT NULL). The table persisted after the creating connection closed. It had zero rows at the P2.2 verification checkpoint.
- **Scope:** A two-column learning table. The agreed nine-field Project model and creation-history requirements have not been connected to this exercise.

### Wrote the parameterized insertion exercise (P2.3)

- **User contribution:** Created [insert_sqlite.py](backend/examples/insert_sqlite.py) from the guided example, using a parameterized INSERT, a one-item tuple of values, explicit commit(), and connection closure. The integer ID is supplied by SQLite rather than entered in the script.
- **AI assistance:** Supplied the example and explained the placeholder, tuple, commit, and close. Inspected the actual script and checked persistence using a new read-only connection; the agent did not execute the insertion script during verification.
- **Verified result:** The practice database contains exactly one row: ID 1, name Fictional Demo: Reading Tracker. This is evidence that the fictional row was committed and can be retrieved after the writing connection closed.
- **Scope and remaining work:** This exercise does not implement full Project validation, creation history, human-review UI, or duplicate prevention. A successful repeat execution adds another practice row. Separate readback is recorded below.

### Wrote the separate readback exercise (P2.4)

- **User contribution:** Created [read_sqlite.py](backend/examples/read_sqlite.py) from the guided example and reported successful execution. The script selects the saved ID/name columns in ID order, retrieves all results with fetchall(), closes the connection, and prints the Python list of tuples.
- **AI assistance:** Explained SELECT, FROM, ORDER BY, the cursor, and fetchall(). Inspected the actual script and executed it twice without editing it or running the insertion script.
- **Verified result:** Both agent executions printed [(1, 'Fictional Demo: Reading Tracker')]. A separate read-only query confirmed that the practice database still contained one row. The separate script demonstrates reading a previously committed record after the insertion process has ended.
- **Scope and remaining work:** This remains a guided two-column learning exercise. The later ID-lookup change to the same script is recorded separately below.

### Added ID lookup and missing-record handling (P2.5)

- **User contribution:** Modified [read_sqlite.py](backend/examples/read_sqlite.py) from the guided example to use WHERE id = ?, a one-item parameter tuple, fetchone(), and an explicit None branch. The inspected file uses absent ID 2 as its example, and the user reported success.
- **AI assistance:** Explained conditional lookup and the difference between fetchall() and fetchone(). Inspected the user's code, ran its ID-2 branch, and independently checked the stored and absent IDs through a read-only connection.
- **Verified result:** The script printed Project not found. for ID 2. Independent queries returned (1, Fictional Demo: Reading Tracker) for ID 1 and None for ID 2; the total row count remained one. Agent verification did not edit the learner's file or write database data.
- **Scope and remaining work:** The function extraction is recorded below. This is still a two-column practice database, without full background validation or creation history.

### Extracted a callable project lookup (P2.6)

- **User contribution:** Refactored [read_sqlite.py](backend/examples/read_sqlite.py) from the guided example to define get_project(project_id), close the connection, and return the tuple or None. Kept the found/missing display logic in the calling code and reported success.
- **AI assistance:** Explained parameters, calls, return values, and the separation between querying and displaying. Inspected and imported the actual function, then called it with IDs 1 and 2.
- **Verified result:** get_project(1) returned (1, Fictional Demo: Reading Tracker); get_project(2) returned None. The agent did not change the learner's file or execute insertion code. At the P2.6 checkpoint, import also ran the top-level demonstration; the subsequent main-guard change is recorded below.
- **Scope and remaining work:** Exception-safe connection cleanup and formal application storage are not implemented by this refactor.

### Made the lookup callable from a separate file (P2.7)

- **User contribution:** Added a main guard to [read_sqlite.py](backend/examples/read_sqlite.py) and wrote [demo_read_project.py](backend/examples/demo_read_project.py) from the guided example to import and call get_project.
- **AI assistance:** Explained the import/direct-execution distinction before the user clarified their existing Python knowledge. Inspected both actual files and ran the direct script, the importing caller, and an import-only check.
- **Verified result:** Direct execution returned the saved tuple; the importing caller printed exactly one labeled query result; import alone produced no demonstration output. The agent did not edit the learner's code or change database contents.
- **Scope and remaining work:** The subsequent SQL schema-change exercise is recorded below. These modules remain practice code; they are not a complete backend application.

### Added a column while preserving the existing practice record (P2.8)

- **User contribution:** Wrote [add_description.py](backend/examples/add_description.py) from the guided example, using PRAGMA table_info to inspect columns, a guard before ALTER TABLE, and a three-column SELECT to inspect the result. Raised the need to organize backend-related files under backend/; the subsequent relocation is recorded below.
- **AI assistance:** Explained CREATE versus ALTER, missing values represented as NULL, and the existing-row problem with directly adding a required column without a value. Inspected the user's script and persisted schema, then reran the script twice to check the existing-column guard.
- **Verified result:** The learning table has id, name, and nullable description TEXT. The original ID/name remain (1, Fictional Demo: Reading Tracker), with description=None. Both agent reruns returned the same single row without adding another column or altering the record. The agent did not edit source files or run ALTER on the learning database during verification.
- **Scope and remaining work:** This is a practice-schema change. The Python Project model already had a required nonblank description, and that rule remains unchanged. Full schema design, data completion, and formal history storage remain future work.

### Requested and approved backend directory organization (L1)

- **User contribution:** Identified that backend-related files should be grouped under backend/, reviewed the proposed app/tests/examples split, and asked to proceed. This is the user's architecture/organization input; the mechanical relocation and fixes were performed by the AI.
- **AI implementation:** Moved the existing model to backend/app, checks to backend/tests, six demonstrations/exercises to backend/examples, and requirements to backend. Added package markers, updated imports, and added [paths.py](backend/app/paths.py) so examples share an absolute path to the existing learning database. Updated [README.md](README.md) commands and the evidence links in this log. Converted the original one-line README from UTF-16 to UTF-8 after an initial patch failure, then completed the update.
- **Verified result:** All nine existing Project acceptance groups passed at their new module path. Model demo, creation, lookup, cross-file call, and guarded column-addition module checks passed. The lookup used the same database after a working-directory change. Creation/insertion/repeated schema addition/readback were also checked in an isolated temporary database, leaving the retained learning database unchanged.
- **Preservation evidence:** SHA-256 comparisons confirmed unchanged bytes for the learning database, the moved Project model, and requirements. Existing root data, virtual environment, and configuration remain in place. No dependencies were installed, and no application storage/API/frontend feature was added.
- **User verification:** Inspection and rerun of the new commands are pending. This task is not credited as independent user implementation or user-run verification.

### Resume material supported so far

Draft at the current learning-prototype scope:

> Implemented a guided Python/SQLite persistence prototype covering table creation, parameterized writes, reusable ID queries, and additive schema changes that preserve existing records.

Supporting details for future discussion: explain how a Python connection passes SQL to SQLite, how a primary key identifies a row, how placeholders bind supplied values, how commit differs from close, how fetchall() returns a list of tuples, how fetchone() returns one row or None, and how a function receives parameters and returns data to its caller. These are discussion topics practiced in the exercises, not a claim of independently designing a complete storage system.

The complete background management application, API, frontend, AI import, and atomic project/history storage are not completed achievements in this log.

## 2026-11-22

### Updated the fictional record using scoped SQL (P2.9)

- **User contribution:** Wrote [update_description.py](backend/examples/update_description.py) from the guided example, using parameterized UPDATE with SET/WHERE, rowcount-based missing-record feedback, explicit commit, and connection cleanup. Reported successful execution/readback.
- **AI assistance:** Explained SQL update scope, parameter order, and commit. Previewed target/control/missing-ID behavior in memory, then inspected the user's actual script and retrieved saved data through a fresh read-only connection.
- **Verified result:** The practice database contains one row with ID 1 and the original name, now with description A fictional app for tracking books. The agent did not update the retained database or edit the learner's script during verification.
- **Scope:** Guided practice only; full Project validation, metadata/change history, and formal audited application updates are still unimplemented.

### Wrote an explicit rollback exercise (P2.10)

- **User contribution:** Wrote [rollback_description.py](backend/examples/rollback_description.py) from the guided example and described its purpose as rolling back the uncommitted UPDATE. The script queries the temporary value, explicitly rolls back, and closes its connection.
- **AI assistance:** Clarified that rollback covers the current transaction's uncommitted changes. Inspected and ran the actual learner module, then verified the saved state with a fresh read-only connection and a database file hash.
- **Verified result:** The module printed the temporary description and Rolled back. The retained row still contains the P2.9 committed description, and database bytes match the pre-run hash. The agent executed the temporary UPDATE/rollback during verification but made no persistent data change or learner-code edit.
- **Scope:** A guided rollback demonstration; real project/history atomic storage is not implemented.

### Added rollback on a mid-transaction SQL failure (P2.11)

- **User contribution:** Wrote [transaction_failure.py](backend/examples/transaction_failure.py) from the guided example: explicitly begin a transaction, perform one valid UPDATE followed by an intentionally failing SQL statement, commit after both, and roll back on sqlite3.Error.
- **AI assistance:** Explained the transaction boundary and failure handling, previewed failure/retry behavior in memory, then inspected and ran the user's actual module.
- **Verified result:** The module printed the expected nonexistent-column error with its rollback message. A fresh connection confirmed the previously committed description was preserved, and the retained database file hash was unchanged. The agent executed the temporary transaction/rollback but made no persistent data change or source edit.
- **Scope:** A guided transaction experiment, not implemented formal project/history storage.

### Chose ordered child tables for project lists (P2.12)

- **User design contribution:** Identified a concrete future retrieval requirement: given a technology requirement such as Python, find projects that used that technology. Questioned the initial JSON recommendation and favored child tables based on that query pattern. This is evidenced requirement/design reasoning, not an implemented query or performance improvement.
- **AI assistance:** Compared JSON text with ordered child rows and revised the recommendation toward child tables for the user's stated item-level retrieval need. Clarified the role of indexing, the continued queryability of JSON, and the difference between technology usage and demonstrated proficiency.
- **Confirmed decision:** The user explicitly selected option two: separate ordered contribution and technology rows linked to each project. The lists remain independently associated with their project; no contribution-to-technology mapping was selected. This is completed user design input, not a measured speed improvement or implemented feature.
- **Scope and remaining work:** Detailed schema, keys, foreign keys, indexes, and technology naming/matching rules remain to discuss. No formal tables, application database, job-analysis feature, or benchmark are implemented by the choice itself.

### Wrote formal parent-table SQL and initialization wrapper (P2.13)

- **User contribution:** Wrote [schema.sql](backend/app/schema.sql) and [init_project_database.py](backend/examples/init_project_database.py) from the guided examples, attempted the module command, and supplied the ImportError traceback for diagnosis.
- **AI assistance and fix:** Explained SQL types/constraints and initialization APIs, inspected the actual files, and found the missing BACKGROUND_DATABASE_PATH definition in paths.py. Added that one-line definition for data/background.sqlite3; the user's SQL and initialization wrapper were not edited.
- **Verified result:** The agent ran the corrected initializer twice successfully. A fresh read-only connection confirmed the ten-column parent table and zero project rows. The practice database's file hash remained unchanged. User verification after the fix is still pending.
- **Scope:** An empty formal parent table only. Ordered child tables, history, full validation at the storage entry point, and atomic confirmed saves remain unimplemented. The one-line path fix and successful agent reruns are AI work, not independent user implementation or user-run success.

### Created the ordered contribution child table (P2.14)

- **User contribution:** Appended project_contributions to [schema.sql](backend/app/schema.sql), with a composite project_id/position primary key and a foreign key to the project. Updated [init_project_database.py](backend/examples/init_project_database.py) to enable foreign keys and display the child columns and enforcement flag, following the guided example.
- **AI assistance:** Explained composite keys, ordered lists, and per-connection foreign-key enforcement. Reviewed the user's actual files, reran initialization twice, and inspected the saved key definitions. Earlier in-memory checks covered invalid associations/positions and preserved duplicate text.
- **Verified result:** The saved contribution table has the expected three columns, composite key, and project reference; initialization reports foreign keys enabled. Project and contribution tables remain empty. Retained database bytes were unchanged by verification; no learner source was edited by the agent.
- **Scope:** Child-table structure only. Confirmed multi-table saves and successful-change history are still unimplemented.

### Created the technology child table and lookup index (P2.15)

- **User contribution:** Appended project_technologies and the nonunique technology-name index to [schema.sql](backend/app/schema.sql), and added table/index inspection output to [init_project_database.py](backend/examples/init_project_database.py), following the guided example. Asked follow-up questions to understand how an index differs from a SELECT and how it locates matching rows.
- **AI assistance:** Explained indexing and its costs, previewed constraints and retrieval in memory, inspected the actual user files, reran initialization twice, and verified saved schema/index metadata through a fresh connection.
- **Verified result:** The technology table has the expected columns, composite key, project reference, and nonunique index on technology. Foreign keys are enabled by the initializer. All three formal fact tables remain empty, and application/practice database hashes were unchanged by verification. No performance benchmark or naming normalization was introduced.
- **Scope:** Schema/index implementation only. No confirmed multi-table save or successful-change history is implemented. The agent did not edit learner code or persist data changes during verification.

### Selected JSON for change-history values (P2.16)

- **User design contribution:** Explicitly chose JSON for each history event's changed-field before/after values, following discussion of whole-event JSON versus field-change rows. Current contribution and technology data remain in the previously selected child tables.
- **AI assistance:** Explained the different query purposes of current facts and past events, preserving the already-agreed confirmation, source, atomicity, and retention rules.
- **Scope:** Completed user design choice only. The history table and successful-save integration remain unimplemented until separately verified.

### Created the successful-change history table (P2.17)

- **User contribution:** Appended project_history to [schema.sql](backend/app/schema.sql) and added its column inspection to [init_project_database.py](backend/examples/init_project_database.py), following the guided example. The schema stores event metadata separately from JSON changes and retains original project IDs without a current-parent FK.
- **AI assistance:** Explained JSON syntax versus business structure and historical retention, previewed constraints in memory, inspected the actual learner files, reran initialization twice, and verified the saved definition.
- **Verified result:** The history table has the expected eight columns, json_valid(changes) guard, and no parent FK. All four retained tables remain empty, and application/practice database hashes were unchanged by verification. The agent did not edit learner source or persist data changes.
- **Scope:** Table structure only. Formal deletion behavior and confirmed atomic facts/history creation remain unimplemented.

### Started creation-history JSON preparation (P2.18)

- **Status:** Instruction only. project_history.py and demo_creation_changes.py were checked absent; user code and execution are pending.
- **AI assistance:** Prepared a helper that converts validated Project fields into JSON before/after entries, and a fictional demo showing serialization/readback. An in-memory preview preserved all nine field values, enum text, nullable values, raw text, and list order through JSON roundtrip.
- **Later completion:** See the 2026-12-05 entry below.

## 2026-12-05

### Resumed and completed creation-history JSON preparation (P2.18)

- **User contribution:** Asked to resume the interrupted step. The JSON event representation follows the user's earlier P2.16 decision.
- **AI implementation:** Added [project_history.py](backend/app/project_history.py) and [demo_creation_changes.py](backend/examples/demo_creation_changes.py).
- **Verified result:** The agent ran the demo and verified that JSON decoding restored all nine fields, including enum text, null values, Unicode, whitespace, and ordered duplicate list entries. These checks ran in memory. User review is pending.

### Guided parent-row insertion and generated ID (P2.19)

- **User participation:** Asked to continue after the detailed creation-history JSON walkthrough. The example follows the user's prior choice of SQLite-generated integer project IDs.
- **AI implementation:** Added [demo_insert_project_row.py](backend/examples/demo_insert_project_row.py), which uses the real schema in memory to insert a fictional parent row and read it by cursor.lastrowid.
- **Verified result:** Two agent runs returned ID 1, the expected project values, and equal UTC creation/update timestamps. The user can rerun the exercise for review.

### Guided ordered child-row insertion (P2.20)

- **User participation:** Asked to continue the guided exercise. The mapping follows the user's earlier choice of ordered child tables.
- **AI implementation:** Extended [demo_insert_project_row.py](backend/examples/demo_insert_project_row.py) to bind the generated project ID and one-based positions in both child-table inserts.
- **Verified result:** The agent ran the module and checked the parent lookup, both lists in original order, and duplicate technology text at separate positions. The exercise ran in memory. User review is pending.

## 2026-12-06

### Guided project and history transaction (P2.21)

- **User participation:** Asked to continue the guided storage work. The exercise uses the ordered child tables and JSON history representation the user previously chose.
- **AI implementation:** Extended [demo_insert_project_row.py](backend/examples/demo_insert_project_row.py) with a history insert in the same transaction as the three fact tables and a deliberate JSON constraint failure.
- **Verified result:** The agent ran the demo and checked that the failure left all four tables empty. A retry committed the matching project ID, timestamp, and nine history field values. User review is pending.

## 2026-12-08

### Confirmed manual project creation (P2.22)

- **User participation.** Asked to advance the project. The implementation follows the confirmation, ordered list, and JSON history decisions established in the guided work.
- **AI implementation.** Added [project_store.py](backend/app/project_store.py) and moved the shared transaction there. The application entry point validates explicitly confirmed data and generates history before writing.
- **Verification.** The agent used fictional data in a temporary database to check reopened readback, rejected requests, and rollback when writing history failed. The existing model tests and transaction demo passed. User review is pending.

### Querying a project's saved history (H1)

- **User participation.** Asked to advance the guided project after discussing validation and database selection.
- **AI implementation.** Added a read-only history query to [project_history.py](backend/app/project_history.py), ordered by event ID and returning decoded before/after values and source metadata.
- **Verification.** The agent checked filtering, ordering, decoded values, source metadata, a history fixture with no current project row, empty lookup, and missing-file behavior using a temporary database. The existing nine model tests passed. User review is pending.

### Minimal FastAPI health endpoint (P3)

- **User participation.** Asked to continue the guided backend implementation after H1.
- **AI implementation.** Added GET /health in [main.py](backend/app/main.py), pinned the preinstalled FastAPI and Uvicorn versions, and documented the local commands.
- **Agent verification.** The agent started Uvicorn on loopback, observed HTTP 200 with the expected JSON, stopped the verification server, and ran all nine existing model tests.
- **Review follow-up.** The user shared Claude's review and its independent loopback check. The agent corrected the layout documentation and recorded the health regression check for P4. The user later reported that their own run succeeded.

### Confirmed project creation endpoint (P4)

- **User participation.** Reported a successful P3 run and asked to continue.
- **AI implementation.** Added POST /projects and the API regression tests, including GET /health. The endpoint reuses the confirmed project storage operation.
- **Verification.** The agent ran all 13 tests successfully. The API tests checked HTTP status codes and persisted rows using temporary SQLite files, including a forced history-write failure. User review is pending.

### Retrieve a project by ID (P5)

- **User participation.** Asked to continue from P4. The readback follows the earlier ordered child-table design.
- **AI implementation.** Added the retrieval route, a stored-project response model, and a read-only lookup of the parent row and both ordered lists.
- **Verification.** The agent ran all 15 tests successfully. Temporary database tests checked exact field readback, order and duplicates, metadata, and the missing-ID response. User review is pending.

### List stored projects (P6)

- **User participation.** Asked to continue the guided implementation. The listing uses the ordered child tables the user chose in P2.12.
- **AI implementation.** Added GET /projects, grouped ordered child rows by project ID in the storage layer, and documented the response.
- **Verification.** The agent ran all 17 tests successfully. Temporary database tests checked the empty array and verified that two stored projects returned in ID order with their own ordered contributions and technologies. User review is pending.

## 2026-12-11

### Guided field comparison for project updates (P7)

- **User participation.** Asked to continue from the P6 checkpoint. This step uses the previously agreed field-level before/after history format.
- **AI implementation.** Added a comparison function and automated checks using fictional projects in memory.
- **Verification.** The agent ran 12 targeted tests successfully. The new checks covered a single-field change, equal content with storage metadata, and reordered technology items with duplicates. User verification and the save behavior for an empty diff are pending.

### Guided SQLite update transaction (P7)

- **User participation.** Asked to continue after the field comparison walkthrough.
- **AI implementation.** Connected the comparison to a confirmed SQLite update. The agent used the previously proposed default of returning a no-change result for identical content, with the timestamp and history preserved.
- **Verification.** The agent ran all 24 tests successfully. Temporary database tests verified committed content and history, identical retry, missing ID, rejection of unconfirmed or invalid input, and rollback of the project and both child lists when history insertion failed. User verification is pending.

### Confirmed project update endpoint (P7)

- **User participation.** Asked to continue after the SQLite update walkthrough.
- **AI implementation.** Added PUT /projects/{project_id} using the existing confirmed update operation. Documented the full request and the changed flag.
- **Verification.** The agent ran all 27 tests successfully. The new tests exercised the FastAPI route with temporary SQLite databases, covering committed updates and readback, identical retries, validation, missing IDs, and a failed history insert. User verification is pending.

## 2026-12-14

### Chose missing-project behavior for deletion (P8)

- **User decision.** Chose HTTP 404 when the target project is absent, including after a prior deletion.
- **AI implementation.** Added the confirmed SQLite deletion transaction and field-level deletion history. The HTTP route is pending.
- **Verification.** The agent ran all 30 tests successfully. Temporary databases verified preservation of prior history, one deletion history entry across repeated requests to storage, rejection without confirmation, and rollback when the history insert fails. User verification is pending.

### Confirmed project deletion endpoint (P8)

- **User participation.** Asked to continue after the SQLite deletion walkthrough. The route follows the user's earlier choice to return HTTP 404 when the project is absent.
- **AI implementation.** Added the confirmed DELETE route and documented its query parameter and status codes.
- **Verification.** The agent ran all 32 tests successfully. Temporary database API tests verified successful deletion, absence from detail and list responses, HTTP 404 on retry, and rejection without valid confirmation. User verification is pending.

### Guided frontend setup (U1)

- **User participation.** Asked to proceed after the project deletion endpoint. This step applies the React, TypeScript, and Vite stack already in the project plan.
- **AI implementation.** Added the static project-entry and saved-project areas, locked frontend dependencies, and documented local startup.
- **Verification.** The agent built the frontend and verified both sections in headless Edge against the local Vite server. User verification is pending.

### Guided project list retrieval (U2)

- **User participation.** Asked for a React introduction, then confirmed understanding and asked to continue.
- **AI implementation.** Connected the saved-project list to FastAPI through the Vite development proxy and added loading, empty, and error feedback.
- **Verification.** The agent built the frontend and verified the empty, populated, and unavailable-backend scenarios in headless Edge using temporary SQLite data. User verification is pending.

## 2026-12-28

### Guided React form inputs (U3)

- **User participation.** Asked to continue after reviewing the React list and local startup steps.
- **AI implementation.** Added controlled name and description fields to ProjectForm with independent whitespace warnings.
- **Verification.** The agent built the frontend and verified input changes and warning behavior in Edge. User verification and form submission are pending.

### Project type and organization fields (U3)

- **User participation.** Asked to continue the guided form work using the five previously selected project categories.
- **AI implementation.** Added the type selector and derived the organization requirement from the selected type.
- **Verification.** The agent built the frontend and verified all five types, whitespace handling, and preservation of entered text in Edge. User review is pending.

### Project month fields and ongoing status (U3)

- **User participation.** Asked to continue the guided React form work.
- **AI implementation.** Added month inputs and a checkbox controlling end-month visibility and validation.
- **Verification.** The agent built the frontend and checked required months, ordering, same-month and cross-year completion, and draft retention in Edge. User review is pending.

### Ordered contribution and technology inputs (U3)

- **User participation.** Asked to continue the form walkthrough. This step reflects the earlier decision to preserve ordered entries in both lists.
- **AI implementation.** Added a reusable React component for adding, editing, and removing list entries.
- **Verification.** The agent built the frontend and verified both lists in Edge, including duplicate values, whitespace validation, and removal of the middle row. User review and submission are pending.

## 2026-12-29

### Guided project request preview (U3)

- **User participation.** Asked to continue after the dynamic list exercise.
- **AI implementation.** Lifted both lists into ProjectForm and added a live JSON draft preview.
- **Verification.** The agent built the frontend and validated two fictional browser drafts with the backend request model. User review and confirmed persistence are pending.

## 2027-01-01

### Confirmed form submission and list refresh (U3)

- **User participation.** Asked to continue after the JSON draft walkthrough.
- **AI implementation.** Connected the form to POST /projects, added explicit confirmation and feedback, and refreshed the list after a successful save.
- **Verification.** The agent ran 32 backend tests and built the frontend. An Edge test with simulated dialog choices exposed duplicate submissions on rapid clicks. After the fix, a fresh temporary SQLite database contained one project and one creation event, and the project remained visible after reload. User verification is pending.
