from contextlib import contextmanager
from datetime import datetime, timezone
import sqlite3

from app.config import get_database_path

@contextmanager
def get_connection():
    conn = sqlite3.connect(get_database_path())
    conn.row_factory = sqlite3.Row
    try:
        yield conn
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()
        
def init_db() -> None:
    with get_connection() as conn:
        conn.execute(
            """CREATE TABLE IF NOT EXISTS incidents (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                title TEXT NOT NULL,
                description TEXT NOT NULL,
                severity TEXT NOT NULL,
                created_at TEXT NOT NULL
            )"""
        )
        
def create_incident(title: str, description: str, severity: str) -> dict:
    with get_connection() as conn:
        created_at = datetime.now(timezone.utc).isoformat()
        cursor = conn.execute(
            "INSERT INTO incidents (title, description, severity, created_at) VALUES (?, ?, ?, ?)",
            (title, description, severity, created_at)
        )
        return {"id": cursor.lastrowid, "title": title, "description": description, "severity": severity, "created_at": created_at}
    
def list_incidents(limit: int = 50) -> list[dict]:
    with get_connection() as conn:
        rows = conn.execute(
            "SELECT id, title, description, severity, created_at FROM incidents ORDER BY id DESC LIMIT ?",
            (limit,),
        ).fetchall()
        
        return [dict(row) for row in rows]
    
def delete_incident(incident_id: int) -> bool:
    with get_connection() as conn:
        cursor = conn.execute(
            "DELETE FROM incidents WHERE id = ?", (incident_id,)
        )
        
        return cursor.rowcount > 0