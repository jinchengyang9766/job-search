CREATE TABLE IF NOT EXISTS projects (
    id INTEGER PRIMARY KEY AUTOINCREMENT,

    name TEXT NOT NULL,

    project_type TEXT NOT NULL
        CHECK (
            project_type IN (
                'personal', 'course', 'company', 'competition', 'other'
            )
        ),

    organization TEXT,
    start_date TEXT NOT NULL,
    end_date TEXT,

    is_ongoing INTEGER NOT NULL
        CHECK (is_ongoing IN (0, 1)),

    description TEXT NOT NULL,

    created_at TEXT NOT NULL,
    updated_at TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS project_contributions (
    project_id INTEGER NOT NULL,
    position INTEGER NOT NULL CHECK (position >= 1),
    contribution TEXT NOT NULL,

    PRIMARY KEY (project_id, position),
    FOREIGN KEY (project_id) REFERENCES projects(id)
);

CREATE TABLE IF NOT EXISTS project_technologies (
    project_id INTEGER NOT NULL,
    position INTEGER NOT NULL CHECK (position >= 1),
    technology TEXT NOT NULL,

    PRIMARY KEY (project_id, position),
    FOREIGN KEY (project_id) REFERENCES projects(id)
);

CREATE INDEX IF NOT EXISTS idx_project_technologies_technology
ON project_technologies (technology);

CREATE TABLE IF NOT EXISTS project_history (
    id INTEGER PRIMARY KEY AUTOINCREMENT,

    project_id INTEGER NOT NULL,

    operation TEXT NOT NULL
        CHECK (operation IN ('create', 'update', 'delete')),

    source_type TEXT NOT NULL
        CHECK (source_type IN ('manual', 'resume_import')),

    operated_at TEXT NOT NULL,

    changes TEXT NOT NULL
        CHECK (json_valid(changes)),

    source_file_id TEXT,
    source_filename TEXT
);