import sqlite3
import os
import logging

from datetime import datetime, timezone
from contextlib import contextmanager


logger = logging.getLogger("oracle_fusion_ai_agent")


# ==========================================
# DATABASE CONFIGURATION
# ==========================================

BASE_DIR = os.path.dirname(
    os.path.dirname(
        os.path.dirname(
            os.path.abspath(__file__)
        )
    )
)

AUDIT_DIR = os.path.join(BASE_DIR, "audit_data")

os.makedirs(AUDIT_DIR, exist_ok=True)

AUDIT_DB_PATH = os.path.join(
    AUDIT_DIR,
    "audit.db"
)


# ==========================================
# DATABASE CONNECTION
# ==========================================

@contextmanager
def get_db_connection():

    connection = sqlite3.connect(
        AUDIT_DB_PATH,
        timeout=10
    )

    connection.row_factory = sqlite3.Row

    try:
        yield connection
        connection.commit()

    except Exception:
        connection.rollback()
        raise

    finally:
        connection.close()


# ==========================================
# INITIALISE AUDIT DATABASE
# ==========================================

def initialize_audit_database():

    try:

        with get_db_connection() as connection:

            cursor = connection.cursor()

            cursor.execute("""
                CREATE TABLE IF NOT EXISTS audit_events (

                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    timestamp TEXT NOT NULL,
                    correlation_id TEXT,
                    event_type TEXT NOT NULL,
                    outcome TEXT,
                    client_id TEXT,
                    role TEXT,
                    category TEXT,
                    message TEXT

                )
            """)

            cursor.execute("""
                CREATE INDEX IF NOT EXISTS
                idx_audit_correlation_id
                ON audit_events(correlation_id)
            """)

            cursor.execute("""
                CREATE INDEX IF NOT EXISTS
                idx_audit_event_type
                ON audit_events(event_type)
            """)

            cursor.execute("""
                CREATE INDEX IF NOT EXISTS
                idx_audit_timestamp
                ON audit_events(timestamp)
            """)

            cursor.execute("""
                CREATE INDEX IF NOT EXISTS
                idx_audit_client_id
                ON audit_events(client_id)
            """)

        logger.info(
            "AUDIT_DATABASE_INITIALIZED | Database: %s",
            AUDIT_DB_PATH
        )

    except sqlite3.Error:

        logger.exception(
            "AUDIT_DATABASE_INITIALIZATION_FAILED"
        )

        raise


# ==========================================
# INSERT AUDIT EVENT
# ==========================================

def insert_audit_event(
    event_type: str,
    outcome: str = None,
    correlation_id: str = None,
    client_id: str = None,
    role: str = None,
    category: str = None,
    message: str = None
):

    timestamp = datetime.now(
        timezone.utc
    ).isoformat()

    try:

        with get_db_connection() as connection:

            cursor = connection.cursor()

            cursor.execute("""
                INSERT INTO audit_events (
                    timestamp,
                    correlation_id,
                    event_type,
                    outcome,
                    client_id,
                    role,
                    category,
                    message
                )
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                timestamp,
                correlation_id,
                event_type,
                outcome,
                client_id,
                role,
                category,
                message
            ))

            audit_id = cursor.lastrowid

        logger.info(
            "AUDIT_EVENT_PERSISTED | Audit ID: %s | Event: %s",
            audit_id,
            event_type
        )

        return audit_id

    except sqlite3.Error:

        logger.exception(
            "AUDIT_EVENT_PERSISTENCE_FAILED | Event: %s",
            event_type
        )

        raise


# ==========================================
# RETRIEVE AUDIT EVENTS
# ==========================================

def get_audit_events(
    correlation_id: str = None,
    client_id: str = None,
    event_type: str = None,
    outcome: str = None,
    start_date: str = None,
    end_date: str = None,
    limit: int = 50,
    offset: int = 0
):

    conditions = []
    parameters = []

    # Correlation ID filter
    if correlation_id:

        conditions.append(
            "correlation_id = ?"
        )

        parameters.append(correlation_id)

    # Client ID filter
    if client_id:

        conditions.append(
            "client_id = ?"
        )

        parameters.append(client_id)

    # Event type filter
    if event_type:

        conditions.append(
            "event_type = ?"
        )

        parameters.append(event_type)

    # Outcome filter
    if outcome:

        conditions.append(
            "outcome = ?"
        )

        parameters.append(outcome)

    # Start date filter
    if start_date:

        conditions.append(
            "timestamp >= ?"
        )

        parameters.append(start_date)

    # End date filter
    if end_date:

        conditions.append(
            "timestamp <= ?"
        )

        parameters.append(end_date)

    # Build WHERE clause
    where_clause = ""

    if conditions:

        where_clause = (
            "WHERE " + " AND ".join(conditions)
        )

    try:

        with get_db_connection() as connection:

            cursor = connection.cursor()

            # Retrieve matching records
            query = f"""
                SELECT *
                FROM audit_events
                {where_clause}
                ORDER BY timestamp DESC, id DESC
                LIMIT ? OFFSET ?
            """

            cursor.execute(
                query,
                parameters + [limit, offset]
            )

            records = [
                dict(row)
                for row in cursor.fetchall()
            ]

            # Retrieve total matching record count
            count_query = f"""
                SELECT COUNT(*)
                FROM audit_events
                {where_clause}
            """

            cursor.execute(
                count_query,
                parameters
            )

            total_records = cursor.fetchone()[0]

        return {
            "records": records,
            "total_records": total_records,
            "limit": limit,
            "offset": offset
        }

    except sqlite3.Error:

        logger.exception(
            "AUDIT_EVENT_RETRIEVAL_FAILED"
        )

        raise