"""Local SQLite text-snippet/clipboard history with dedupe and pinning."""

from __future__ import annotations

import hashlib
import sqlite3
import time


class ClipboardHistory:
    def __init__(self, path=":memory:", max_items=1000):
        self.conn = sqlite3.connect(str(path))
        self.conn.row_factory = sqlite3.Row
        self.max_items = int(max_items)
        self.conn.execute(
            """CREATE TABLE IF NOT EXISTS clips (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                hash TEXT UNIQUE NOT NULL,
                text TEXT NOT NULL,
                pinned INTEGER NOT NULL DEFAULT 0,
                use_count INTEGER NOT NULL DEFAULT 0,
                created_at REAL NOT NULL,
                last_used_at REAL
            )"""
        )
        self.conn.commit()

    def close(self):
        self.conn.close()

    def __enter__(self):
        return self

    def __exit__(self, *exc):
        self.close()
        return False

    @staticmethod
    def _hash(text):
        return hashlib.sha256(str(text).encode("utf-8")).hexdigest()

    def add(self, text):
        text = str(text)
        digest = self._hash(text)
        now = time.time()
        existing = self.conn.execute("SELECT id FROM clips WHERE hash = ?", (digest,)).fetchone()
        if existing:
            self.conn.execute(
                "UPDATE clips SET last_used_at = ?, use_count = use_count + 1 WHERE id = ?",
                (now, existing["id"]),
            )
            self.conn.commit()
            return existing["id"]
        cursor = self.conn.execute(
            "INSERT INTO clips (hash, text, pinned, use_count, created_at, last_used_at) "
            "VALUES (?, ?, 0, 1, ?, ?)",
            (digest, text, now, now),
        )
        self.conn.commit()
        self._prune()
        return cursor.lastrowid

    def _prune(self):
        count = self.conn.execute("SELECT COUNT(*) FROM clips").fetchone()[0]
        excess = count - self.max_items
        if excess <= 0:
            return
        self.conn.execute(
            "DELETE FROM clips WHERE id IN "
            "(SELECT id FROM clips WHERE pinned = 0 ORDER BY last_used_at ASC LIMIT ?)",
            (excess,),
        )
        self.conn.commit()

    def get(self, clip_id):
        row = self.conn.execute("SELECT * FROM clips WHERE id = ?", (clip_id,)).fetchone()
        return dict(row) if row else None

    def search(self, query, limit=20):
        rows = self.conn.execute(
            "SELECT * FROM clips WHERE text LIKE ? ORDER BY pinned DESC, last_used_at DESC LIMIT ?",
            (f"%{query}%", int(limit)),
        ).fetchall()
        return [dict(row) for row in rows]

    def recent(self, limit=20):
        rows = self.conn.execute(
            "SELECT * FROM clips ORDER BY pinned DESC, last_used_at DESC LIMIT ?", (int(limit),)
        ).fetchall()
        return [dict(row) for row in rows]

    def pin(self, clip_id, pinned=True):
        cursor = self.conn.execute(
            "UPDATE clips SET pinned = ? WHERE id = ?", (1 if pinned else 0, clip_id)
        )
        self.conn.commit()
        return (cursor.rowcount or 0) > 0

    def remove(self, clip_id):
        cursor = self.conn.execute("DELETE FROM clips WHERE id = ?", (clip_id,))
        self.conn.commit()
        return (cursor.rowcount or 0) > 0

    def count(self):
        return int(self.conn.execute("SELECT COUNT(*) FROM clips").fetchone()[0])
