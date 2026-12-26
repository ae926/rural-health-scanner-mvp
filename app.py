import sqlite3
import uuid
from datetime import datetime, timezone

DB_PATH = "rural_health.db"


def get_connection(db_path: str = DB_PATH) -> sqlite3.Connection:
    conn = sqlite3.connect(db_path)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON;")
    conn.execute("PRAGMA journal_mode = WAL;")
    return conn


def init_db(db_path: str = DB_PATH) -> None:
    with get_connection(db_path) as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS patients (
                id TEXT PRIMARY KEY,
                full_name TEXT NOT NULL,
                age INTEGER,
                village TEXT,
                created_at TEXT NOT NULL
            )
        """)
        conn.execute("""
            CREATE TABLE IF NOT EXISTS symptom_logs (
                id TEXT PRIMARY KEY,
                patient_id TEXT NOT NULL,
                symptoms TEXT NOT NULL,
                severity TEXT DEFAULT 'mild',
                notes TEXT,
                recorded_at TEXT NOT NULL,
                synced INTEGER NOT NULL DEFAULT 0,
                FOREIGN KEY (patient_id) REFERENCES patients (id)
            )
        """)


def add_patient(
    full_name: str,
    age: int | None = None,
    village: str | None = None,
    db_path: str = DB_PATH,
) -> str:
    patient_id = str(uuid.uuid4())
    created_at = datetime.now(timezone.utc).isoformat()
    with get_connection(db_path) as conn:
        conn.execute(
            """
            INSERT INTO patients (id, full_name, age, village, created_at)
            VALUES (?, ?, ?, ?, ?)
            """,
            (patient_id, full_name, age, village, created_at),
        )
    return patient_id


def log_symptom(
    patient_id: str,
    symptoms: str,
    severity: str = "mild",
    notes: str | None = None,
    db_path: str = DB_PATH,
) -> str:
    log_id = str(uuid.uuid4())
    recorded_at = datetime.now(timezone.utc).isoformat()
    with get_connection(db_path) as conn:
        conn.execute(
            """
            INSERT INTO symptom_logs (id, patient_id, symptoms, severity, notes, recorded_at, synced)
            VALUES (?, ?, ?, ?, ?, ?, 0)
            """,
            (log_id, patient_id, symptoms, severity, notes, recorded_at),
        )
    return log_id


def get_unsynced_logs(db_path: str = DB_PATH) -> list[dict]:
    with get_connection(db_path) as conn:
        rows = conn.execute("""
            SELECT s.id, s.patient_id, p.full_name, p.village,
                   s.symptoms, s.severity, s.notes, s.recorded_at
            FROM symptom_logs s
            JOIN patients p ON s.patient_id = p.id
            WHERE s.synced = 0
            ORDER BY s.recorded_at ASC
        """).fetchall()
    return [dict(row) for row in rows]


def mark_logs_synced(log_ids: list[str], db_path: str = DB_PATH) -> None:
    if not log_ids:
        return
    placeholders = ",".join("?" for _ in log_ids)
    with get_connection(db_path) as conn:
        conn.execute(
            f"UPDATE symptom_logs SET synced = 1 WHERE id IN ({placeholders})",
            log_ids,
        )


def main() -> None:
    init_db()
    print("Offline-First Rural Health Assistant initialized.")

    # Quick demo workflow
    patient_id = add_patient("Aline Uwimana", age=29, village="Nyamata")
    log_symptom(
        patient_id=patient_id,
        symptoms="fever, headache",
        severity="moderate",
        notes="Logged offline during community visit.",
    )

    pending = get_unsynced_logs()
    print(f"Pending records waiting to sync: {len(pending)}")
    for entry in pending:
        print(
            f"- {entry['full_name']} ({entry['village']}): "
            f"{entry['symptoms']} [{entry['severity']}]"
        )


if __name__ == "__main__":
    main()
