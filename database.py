import json
import sqlite3
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, List

DB_PATH = Path(__file__).resolve().parent / "interview_sim.db"


def get_connection(db_path: Path = DB_PATH) -> sqlite3.Connection:
    conn = sqlite3.connect(db_path)
    conn.row_factory = sqlite3.Row
    return conn


def init_db(db_path: Path = DB_PATH) -> None:
    with get_connection(db_path) as conn:
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS interview_attempts (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                created_at TEXT NOT NULL,
                role TEXT NOT NULL,
                experience_level TEXT NOT NULL,
                category TEXT NOT NULL,
                question_text TEXT NOT NULL,
                user_answer TEXT NOT NULL,
                score_out_of_10 REAL NOT NULL,
                verdict TEXT NOT NULL,
                evaluation_json TEXT NOT NULL
            )
            """
        )
        conn.commit()


def save_attempt(
    role: str,
    experience_level: str,
    category: str,
    question_text: str,
    user_answer: str,
    evaluation_dict: Dict[str, Any],
    db_path: Path = DB_PATH,
) -> int:
    init_db(db_path)
    now_iso = datetime.now(timezone.utc).isoformat()
    with get_connection(db_path) as conn:
        cursor = conn.execute(
            """
            INSERT INTO interview_attempts (
                created_at, role, experience_level, category,
                question_text, user_answer, score_out_of_10, verdict, evaluation_json
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                now_iso,
                role,
                experience_level,
                category,
                question_text,
                user_answer,
                float(evaluation_dict.get("score_out_of_10", 0.0)),
                str(evaluation_dict.get("verdict", "Needs Improvement")),
                json.dumps(evaluation_dict),
            ),
        )
        conn.commit()
        return int(cursor.lastrowid)


def list_recent_attempts(limit: int = 25, db_path: Path = DB_PATH) -> List[Dict[str, Any]]:
    init_db(db_path)
    with get_connection(db_path) as conn:
        rows = conn.execute(
            """
            SELECT id, created_at, role, experience_level, category,
                   question_text, user_answer, score_out_of_10, verdict, evaluation_json
            FROM interview_attempts
            ORDER BY id DESC
            LIMIT ?
            """,
            (limit,),
        ).fetchall()

    results: List[Dict[str, Any]] = []
    for row in rows:
        item = dict(row)
        try:
            item["evaluation"] = json.loads(item.pop("evaluation_json"))
        except Exception:
            item["evaluation"] = {}
        results.append(item)
    return results