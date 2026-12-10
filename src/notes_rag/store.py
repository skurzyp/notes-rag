"""SQLite + sqlite-vec storage for chunks and their embeddings."""

import sqlite3
import struct
from pathlib import Path

import sqlite_vec

DB_PATH = Path.home() / ".local/share/notes-rag/index.db"
DIM = 768


def connect() -> sqlite3.Connection:
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    db = sqlite3.connect(DB_PATH)
    db.enable_load_extension(True)
    sqlite_vec.load(db)
    db.executescript(
        f"""
        CREATE TABLE IF NOT EXISTS files (path TEXT PRIMARY KEY, mtime REAL);
        CREATE TABLE IF NOT EXISTS chunks (id INTEGER PRIMARY KEY, path TEXT, heading TEXT, text TEXT);
        CREATE VIRTUAL TABLE IF NOT EXISTS vec USING vec0(embedding float[{DIM}]);
        """
    )
    return db


def pack(v: list[float]) -> bytes:
    return struct.pack(f"{len(v)}f", *v)


def nearest(db: sqlite3.Connection, query: list[float], k: int = 6):
    return db.execute(
        """
        SELECT chunks.path, chunks.heading, chunks.text, distance
        FROM vec JOIN chunks ON chunks.id = vec.rowid
        WHERE embedding MATCH ? AND k = ?
        ORDER BY distance
        """,
        (pack(query), k),
    ).fetchall()
