"""
Logging System - Database Module
Saves call analysis results to a local SQLite database.
Stores caller_id, risk score, decision, timestamp, and encrypted log.
"""

import sqlite3
import json
from datetime import datetime

# Path to the SQLite database file
DB_PATH = "database/fraud_shield_logs.db"


def init_db():
    """
    Create the logs table if it doesn't exist.
    Called automatically when the module is first used.
    """
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS call_logs (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            caller_id TEXT NOT NULL,
            risk_score REAL NOT NULL,
            risk_level TEXT NOT NULL,
            decision TEXT NOT NULL,
            timestamp TEXT NOT NULL,
            encrypted_log TEXT NOT NULL
        )
    """)

    conn.commit()
    conn.close()


def save_log(
    caller_id: str,
    risk_score: float,
    risk_level: str,
    decision: str,
    encrypted_log: dict
):
    """
    Save a call analysis log entry to the SQLite database.

    Args:
        caller_id: The caller's ID or phone number
        risk_score: Final combined risk score (0.0 to 1.0)
        risk_level: "LOW", "MEDIUM", or "HIGH"
        decision: "ALLOW", "WARN", or "BLOCK"
        encrypted_log: Dictionary with encrypted payload and SHA-3 hash
    """
    # Ensure the database and table exist
    init_db()

    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()

    # Current UTC timestamp
    timestamp = datetime.utcnow().isoformat()

    # Store encrypted log as a JSON string
    encrypted_log_str = json.dumps(encrypted_log)

    cursor.execute("""
        INSERT INTO call_logs (caller_id, risk_score, risk_level, decision, timestamp, encrypted_log)
        VALUES (?, ?, ?, ?, ?, ?)
    """, (caller_id, risk_score, risk_level, decision, timestamp, encrypted_log_str))

    conn.commit()
    conn.close()

    print(f"[Logger] Log saved: caller_id={caller_id}, risk={risk_score:.3f}, decision={decision}, time={timestamp}")


def get_all_logs() -> list:
    """
    Retrieve all call logs from the database (for debugging/admin).

    Returns:
        List of log dictionaries
    """
    init_db()
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()

    cursor.execute("SELECT * FROM call_logs ORDER BY timestamp DESC")
    rows = cursor.fetchall()
    conn.close()

    # Convert rows to list of dicts
    logs = []
    for row in rows:
        logs.append({
            "id": row[0],
            "caller_id": row[1],
            "risk_score": row[2],
            "risk_level": row[3],
            "decision": row[4],
            "timestamp": row[5]
            # encrypted_log excluded for brevity
        })

    return logs
