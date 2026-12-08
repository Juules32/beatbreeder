import json
import sqlite3
import threading

from .evolution_types import Algorithm, Groove

DB_PATH = "beatbreeder.sqlite3"

_connection = sqlite3.connect(DB_PATH, check_same_thread=False)
_lock = threading.Lock() # Lock needed because flask is multithreaded

with _lock, _connection:
    _ = _connection.execute("""
        CREATE TABLE IF NOT EXISTS solutions (
            id        INTEGER PRIMARY KEY,
            algorithm TEXT NOT NULL,
            population BLOB NOT NULL,
            selected  INTEGER NOT NULL,
            groove    TEXT NOT NULL
        )
    """)

def save(algorithm: Algorithm, population: bytes, selected: int, groove: Groove) -> int:
    with _lock, _connection:
        cursor = _connection.execute(
            "INSERT INTO solutions (algorithm, population, selected, groove) VALUES (?, ?, ?, ?)",
            (algorithm.value, population, selected, json.dumps(groove)),
        )
        assert cursor.lastrowid is not None
        return cursor.lastrowid

def list_solutions(algorithm: Algorithm) -> list[tuple[int, Groove]]:
    with _lock:
        rows: list[tuple[int, str]] = _connection.execute(
            "SELECT id, groove FROM solutions WHERE algorithm = ? ORDER BY id DESC",
            (algorithm.value,),
        ).fetchall()
    return [(id, json.loads(groove)) for id, groove in rows]

def get(id: int) -> tuple[bytes, int] | None:
    with _lock:
        row: tuple[bytes, int] | None = _connection.execute(
            "SELECT population, selected FROM solutions WHERE id = ?",
            (id,),
        ).fetchone()
    return row
