TABLES = {
    "projects": """
        CREATE TABLE IF NOT EXISTS projects (
            id          INTEGER PRIMARY KEY AUTOINCREMENT,
            slug        TEXT    UNIQUE NOT NULL,
            name        TEXT    NOT NULL,
            status      TEXT    NOT NULL DEFAULT 'on-track',
            owner       TEXT,
            created_at  TEXT    NOT NULL DEFAULT (datetime('now')),
            updated_at  TEXT    NOT NULL DEFAULT (datetime('now'))
        )
    """,
    "todos": """
        CREATE TABLE IF NOT EXISTS todos (
            id          INTEGER PRIMARY KEY AUTOINCREMENT,
            project_id  INTEGER NOT NULL REFERENCES projects(id),
            task        TEXT    NOT NULL,
            due         TEXT,
            done        INTEGER NOT NULL DEFAULT 0,
            created_at  TEXT    NOT NULL DEFAULT (datetime('now'))
        )
    """,
    "risks": """
        CREATE TABLE IF NOT EXISTS risks (
            id          INTEGER PRIMARY KEY AUTOINCREMENT,
            project_id  INTEGER NOT NULL REFERENCES projects(id),
            risk        TEXT    NOT NULL,
            severity    TEXT    NOT NULL DEFAULT 'medium',
            mitigation  TEXT
        )
    """,
    "milestones": """
        CREATE TABLE IF NOT EXISTS milestones (
            id          INTEGER PRIMARY KEY AUTOINCREMENT,
            project_id  INTEGER NOT NULL REFERENCES projects(id),
            name        TEXT    NOT NULL,
            date        TEXT    NOT NULL
        )
    """,
    "kanban_columns": """
        CREATE TABLE IF NOT EXISTS kanban_columns (
            id          INTEGER PRIMARY KEY AUTOINCREMENT,
            project_id  INTEGER NOT NULL REFERENCES projects(id),
            name        TEXT    NOT NULL,
            position    INTEGER NOT NULL DEFAULT 0
        )
    """,
    "kanban_tasks": """
        CREATE TABLE IF NOT EXISTS kanban_tasks (
            id          INTEGER PRIMARY KEY AUTOINCREMENT,
            column_id   INTEGER NOT NULL REFERENCES kanban_columns(id),
            title       TEXT    NOT NULL,
            priority    TEXT    NOT NULL DEFAULT 'medium',
            position    INTEGER NOT NULL DEFAULT 0
        )
    """,
    "interviews": """
        CREATE TABLE IF NOT EXISTS interviews (
            id          INTEGER PRIMARY KEY AUTOINCREMENT,
            company     TEXT    NOT NULL,
            role        TEXT    NOT NULL,
            stage       TEXT,
            date        TEXT,
            notes       TEXT,
            next_step   TEXT,
            created_at  TEXT    NOT NULL DEFAULT (datetime('now'))
        )
    """,
    "pnl": """
        CREATE TABLE IF NOT EXISTS pnl (
            id          INTEGER PRIMARY KEY AUTOINCREMENT,
            month       TEXT    NOT NULL,
            year        INTEGER NOT NULL,
            revenue     REAL    NOT NULL DEFAULT 0,
            expenses    REAL    NOT NULL DEFAULT 0,
            pnl         REAL    NOT NULL DEFAULT 0,
            UNIQUE(month, year)
        )
    """,
    "meetings": """
        CREATE TABLE IF NOT EXISTS meetings (
            id          INTEGER PRIMARY KEY AUTOINCREMENT,
            project_id  INTEGER NOT NULL REFERENCES projects(id),
            date        TEXT    NOT NULL,
            content     TEXT,
            created_at  TEXT    NOT NULL DEFAULT (datetime('now'))
        )
    """,
    "links": """
        CREATE TABLE IF NOT EXISTS links (
            id          INTEGER PRIMARY KEY AUTOINCREMENT,
            project_id  INTEGER NOT NULL REFERENCES projects(id),
            name        TEXT    NOT NULL,
            path        TEXT,
            url         TEXT,
            type        TEXT    NOT NULL DEFAULT 'url'
        )
    """,
    "ventures": """
        CREATE TABLE IF NOT EXISTS ventures (
            id          INTEGER PRIMARY KEY AUTOINCREMENT,
            slug        TEXT    UNIQUE NOT NULL,
            name        TEXT    NOT NULL,
            status      TEXT    NOT NULL DEFAULT 'active',
            owner       TEXT,
            created_at  TEXT    NOT NULL DEFAULT (datetime('now')),
            updated_at  TEXT    NOT NULL DEFAULT (datetime('now'))
        )
    """,
}
