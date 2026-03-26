import sqlite3
import logging
from pathlib import Path

from schema import TABLES

log = logging.getLogger(__name__)

DB_PATH = Path(__file__).parent / "dashboard.db"


def get_connection():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA journal_mode=WAL")
    conn.execute("PRAGMA foreign_keys=ON")
    return conn


def init_db():
    db_exists = DB_PATH.exists()

    if not db_exists:
        log.info("Database not found — creating %s", DB_PATH)
    else:
        log.info("Database found at %s", DB_PATH)

    conn = get_connection()
    try:
        for table_name, ddl in TABLES.items():
            conn.execute(ddl)
            log.info("Table ready: %s", table_name)
        conn.commit()
        log.info("Database initialisation complete (%d tables)", len(TABLES))
    finally:
        conn.close()
