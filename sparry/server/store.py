"""SQLite record of every session. Events are only ever added, never changed."""
import json
import sqlite3
import time

from . import config


class Store:
    def __init__(self, path=None) -> None:
        config.DATA.mkdir(parents=True, exist_ok=True)
        self.db = sqlite3.connect(path or config.DATA / "sparry.db")
        self.db.row_factory = sqlite3.Row
        self.db.executescript("""
            PRAGMA journal_mode = WAL;
            PRAGMA foreign_keys = ON;
            CREATE TABLE IF NOT EXISTS sessions (
                id TEXT PRIMARY KEY, mode TEXT NOT NULL CHECK (mode IN ('learning', 'assessment')),
                status TEXT NOT NULL CHECK (status IN ('open', 'done', 'void', 'released')),
                created REAL NOT NULL, setup TEXT NOT NULL, report TEXT);
            CREATE TABLE IF NOT EXISTS events (
                id INTEGER PRIMARY KEY, session TEXT NOT NULL REFERENCES sessions(id),
                at REAL NOT NULL, kind TEXT NOT NULL, data TEXT NOT NULL);
            CREATE INDEX IF NOT EXISTS events_session ON events(session, id);
        """)

    def create(self, sid: str, mode: str, setup: dict) -> None:
        with self.db:
            self.db.execute("INSERT INTO sessions VALUES (?, ?, 'open', ?, ?, NULL)", (sid, mode, time.time(), json.dumps(setup, ensure_ascii=False)))

    def add(self, sid: str, kind: str, **data) -> None:
        with self.db:
            self.db.execute("INSERT INTO events (session, at, kind, data) VALUES (?, ?, ?, ?)", (sid, time.time(), kind, json.dumps(data, ensure_ascii=False)))

    def finish(self, sid: str, status: str, report: dict | None = None) -> None:
        with self.db:
            self.db.execute("UPDATE sessions SET status = ?, report = COALESCE(?, report) WHERE id = ?",
                            (status, json.dumps(report, ensure_ascii=False) if report else None, sid))

    def session(self, sid: str) -> dict | None:
        row = self.db.execute("SELECT * FROM sessions WHERE id = ?", (sid,)).fetchone()
        return self._row(row) if row else None

    def sessions(self, mode: str, limit: int = 50) -> list[dict]:
        return [self._row(r) for r in self.db.execute("SELECT * FROM sessions WHERE mode = ? ORDER BY created DESC LIMIT ?", (mode, limit))]

    def events(self, sid: str) -> list[dict]:
        return [{"at": r["at"], "kind": r["kind"], **json.loads(r["data"])} for r in self.db.execute("SELECT * FROM events WHERE session = ? ORDER BY id", (sid,))]

    @staticmethod
    def _row(r: sqlite3.Row) -> dict:
        return {**dict(r), "setup": json.loads(r["setup"]), "report": json.loads(r["report"]) if r["report"] else None}
