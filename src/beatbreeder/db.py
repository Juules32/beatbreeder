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
            genome    BLOB NOT NULL, -- pickled, only ever written by the server
            groove    TEXT NOT NULL
        )
    """)

def save(algorithm: Algorithm, genome: bytes, groove: Groove) -> int:
    with _lock, _connection:
        cursor = _connection.execute(
            "INSERT INTO solutions (algorithm, genome, groove) VALUES (?, ?, ?)",
            (algorithm.value, genome, json.dumps(groove)),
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

def get(id: int) -> tuple[Algorithm, bytes] | None:
    with _lock:
        row: tuple[str, bytes] | None = _connection.execute(
            "SELECT algorithm, genome FROM solutions WHERE id = ?",
            (id,),
        ).fetchone()
    if row is None:
        return None
    return Algorithm(row[0]), row[1]
