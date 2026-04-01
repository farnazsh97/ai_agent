# agent/violation_store.py

import os
import sqlite3
from typing import Optional, List, Dict, Any

DB_PATH = "data/violations.db"
print("DB_PATH =", os.path.abspath(DB_PATH))


def get_connection() -> sqlite3.Connection:
    os.makedirs("data", exist_ok=True)
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def initialize_database() -> None:
    """
    One row = one full incident/case result.
    """
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS violations (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            person_id TEXT,
            person_role TEXT,
            incident_file TEXT,
            decision TEXT NOT NULL,
            violation_result_text TEXT,
            severity TEXT,
            severity_reason TEXT,
            sanction_level TEXT,
            recommended_action TEXT,
            sanction_reason TEXT,
            created_at TEXT DEFAULT CURRENT_TIMESTAMP
        )
    """)

    conn.commit()
    conn.close()


def insert_case_result(
    person_id: Optional[str],
    person_role: Optional[str],
    incident_file: str,
    decision: str,
    violation_result_text: Optional[str] = None,
    severity: Optional[str] = None,
    severity_reason: Optional[str] = None,
    sanction_level: Optional[str] = None,
    recommended_action: Optional[str] = None,
    sanction_reason: Optional[str] = None,
) -> None:
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        INSERT INTO violations (
            person_id,
            person_role,
            incident_file,
            decision,
            violation_result_text,
            severity,
            severity_reason,
            sanction_level,
            recommended_action,
            sanction_reason
        )
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    """, (
        person_id,
        person_role,
        incident_file,
        decision,
        violation_result_text,
        severity,
        severity_reason,
        sanction_level,
        recommended_action,
        sanction_reason,
    ))

    conn.commit()
    conn.close()


def get_all_violations() -> List[Dict[str, Any]]:
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT *
        FROM violations
        ORDER BY id ASC
    """)

    rows = cursor.fetchall()
    conn.close()

    return [dict(row) for row in rows]


def get_violations_by_person(person_id: str) -> List[Dict[str, Any]]:
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT *
        FROM violations
        WHERE person_id = ?
        ORDER BY id ASC
    """, (person_id,))

    rows = cursor.fetchall()
    conn.close()

    return [dict(row) for row in rows]


def count_violations_by_person(person_id: str) -> int:
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT COUNT(*) AS count
        FROM violations
        WHERE person_id = ?
          AND LOWER(decision) = 'violation'
    """, (person_id,))

    row = cursor.fetchone()
    conn.close()

    if row is None:
        return 0

    return int(row["count"])