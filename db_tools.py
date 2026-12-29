import json
import os
import sqlite3
from pathlib import Path
from typing import Any, Dict, List, Optional

DEFAULT_DB_PATH = os.getenv("SQLITE_DB_PATH", "data/app.db")


class SQLiteToolkit:
    """Basic SQLite CRUD toolkit for Agno agents."""

    def __init__(self, db_path: str = DEFAULT_DB_PATH) -> None:
        self.db_path = Path(db_path)
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        self._init_db()

    def _connect(self) -> sqlite3.Connection:
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        return conn

    def _init_db(self) -> None:
        with self._connect() as conn:
            conn.execute(
                """
                CREATE TABLE IF NOT EXISTS notes (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    title TEXT NOT NULL,
                    content TEXT NOT NULL,
                    category TEXT DEFAULT 'general',
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
                """
            )
            conn.commit()

    def query_sql(self, sql: str, params: Optional[List[Any]] = None) -> str:
        """Execute a read-only SQL SELECT/PRAGMA query and return JSON rows."""
        normalized = sql.strip().lstrip("(").upper()
        if not (normalized.startswith("SELECT") or normalized.startswith("PRAGMA")):
            return json.dumps({"error": "Only SELECT or PRAGMA queries are allowed in query_sql."})

        try:
            with self._connect() as conn:
                cur = conn.execute(sql, params or [])
                rows = [dict(r) for r in cur.fetchall()]
            return json.dumps({"row_count": len(rows), "rows": rows}, default=str)
        except sqlite3.Error as exc:
            return json.dumps({"error": str(exc)})

    def insert_record(
        self,
        title: str,
        content: str,
        category: str = "general",
    ) -> str:
        """Insert a new record into the notes table and return the created row."""
        try:
            with self._connect() as conn:
                cur = conn.execute(
                    "INSERT INTO notes (title, content, category) VALUES (?, ?, ?)",
                    (title.strip(), content.strip(), category.strip() or "general"),
                )
                conn.commit()
                row_id = cur.lastrowid
                row = conn.execute("SELECT * FROM notes WHERE id = ?", (row_id,)).fetchone()
            return json.dumps({"status": "inserted", "record": dict(row)}, default=str)
        except sqlite3.Error as exc:
            return json.dumps({"error": str(exc)})

    def retrieve_records(
        self,
        record_id: Optional[int] = None,
        category: Optional[str] = None,
        search_text: Optional[str] = None,
        limit: int = 20,
    ) -> str:
        """Retrieve records from notes by id, category, or keyword search."""
        clauses: List[str] = []
        params: List[Any] = []

        if record_id is not None:
            clauses.append("id = ?")
            params.append(record_id)
        if category:
            clauses.append("category = ?")
            params.append(category)
        if search_text:
            clauses.append("(title LIKE ? OR content LIKE ?)")
            like = f"%{search_text}%"
            params.extend([like, like])

        where_sql = f"WHERE {' AND '.join(clauses)}" if clauses else ""
        sql = f"SELECT * FROM notes {where_sql} ORDER BY id DESC LIMIT ?"
        params.append(max(1, min(limit, 200)))

        try:
            with self._connect() as conn:
                rows = [dict(r) for r in conn.execute(sql, params).fetchall()]
            return json.dumps({"count": len(rows), "records": rows}, default=str)
        except sqlite3.Error as exc:
            return json.dumps({"error": str(exc)})


def build_sqlite_tools(db_path: str = DEFAULT_DB_PATH) -> List[Any]:
    """Return bound tool callables compatible with Agno Agent(tools=...)."""
    toolkit = SQLiteToolkit(db_path=db_path)
    return [
        toolkit.query_sql,
        toolkit.insert_record,
        toolkit.retrieve_records,
    ]
