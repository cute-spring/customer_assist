from __future__ import annotations

import json
import sqlite3
from pathlib import Path


class SqliteVecStore:
    def __init__(self, db_path: Path) -> None:
        self.db_path = db_path
        self._available = False
        self._load_error: str | None = None
        self._init_connection()

    @property
    def available(self) -> bool:
        return self._available

    @property
    def load_error(self) -> str | None:
        return self._load_error

    def _init_connection(self) -> None:
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        conn = sqlite3.connect(self.db_path)
        try:
            try:
                import sqlite_vec
            except ImportError as exc:
                self._load_error = f"sqlite_vec import failed: {exc}"
                return
            conn.enable_load_extension(True)
            sqlite_vec.load(conn)
            conn.enable_load_extension(False)
            self._available = True
        except Exception as exc:
            self._load_error = f"sqlite_vec load failed: {exc}"
        finally:
            conn.close()

    def rebuild(self, vectors: list[tuple[str, list[float]]]) -> bool:
        if not self._available or not vectors:
            return False

        dimension = len(vectors[0][1])
        if dimension <= 0:
            return False

        conn = sqlite3.connect(self.db_path)
        try:
            conn.enable_load_extension(True)
            import sqlite_vec

            sqlite_vec.load(conn)
            conn.enable_load_extension(False)
            cur = conn.cursor()
            cur.execute("drop table if exists intent_vectors")
            cur.execute(
                f"create virtual table intent_vectors using vec0(intent_id text, embedding float[{dimension}])"
            )
            cur.executemany(
                "insert into intent_vectors(intent_id, embedding) values (?, ?)",
                [(intent_id, json.dumps(embedding)) for intent_id, embedding in vectors],
            )
            conn.commit()
            return True
        except Exception as exc:
            self._load_error = f"sqlite_vec rebuild failed: {exc}"
            return False
        finally:
            conn.close()

    def search(self, query_embedding: list[float], top_k: int = 20) -> list[tuple[str, float]]:
        if not self._available or not query_embedding:
            return []

        conn = sqlite3.connect(self.db_path)
        try:
            conn.enable_load_extension(True)
            import sqlite_vec

            sqlite_vec.load(conn)
            conn.enable_load_extension(False)
            cur = conn.cursor()
            rows = cur.execute(
                "select intent_id, distance from intent_vectors where embedding match ? and k = ?",
                (json.dumps(query_embedding), int(top_k)),
            ).fetchall()
            results: list[tuple[str, float]] = []
            for intent_id, distance in rows:
                dist = float(distance)
                sim = 1.0 / (1.0 + max(0.0, dist))
                results.append((str(intent_id), round(sim, 4)))
            return results
        except Exception as exc:
            self._load_error = f"sqlite_vec search failed: {exc}"
            return []
        finally:
            conn.close()
