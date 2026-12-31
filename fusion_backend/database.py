import sqlite3
from pathlib import Path

# Determine database location
BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "data"

# Create data directory if it doesn't exist
DATA_DIR.mkdir(exist_ok=True)

DATABASE_PATH = DATA_DIR / "fusion_erp.db"


def get_connection():

    connection = sqlite3.connect(DATABASE_PATH)

    connection.row_factory = sqlite3.Row

    return connection


def initialize_database():

    connection = get_connection()
    cursor = connection.cursor()

    # Invoice table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS invoices (
            invoice_number TEXT PRIMARY KEY,
            supplier_name TEXT NOT NULL,
            amount REAL NOT NULL,
            currency TEXT NOT NULL,
            status TEXT NOT NULL,
            due_date TEXT
        )
    """)

    # Payment table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS payments (
            payment_number TEXT PRIMARY KEY,
            supplier_name TEXT NOT NULL,
            amount REAL NOT NULL,
            currency TEXT NOT NULL,
            status TEXT NOT NULL,
            payment_date TEXT,
            payment_method TEXT
        )
    """)

    # Supplier table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS suppliers (
            supplier_id TEXT PRIMARY KEY,
            supplier_name TEXT NOT NULL,
            supplier_number TEXT NOT NULL,
            supplier_type TEXT,
            status TEXT,
            city TEXT,
            country TEXT,
            payment_terms TEXT
        )
    """)

    connection.commit()
    connection.close()

    print("Simulated Oracle Fusion database initialized successfully.")


if __name__ == "__main__":
    initialize_database()


def seed_database():

    connection = get_connection()
    cursor = connection.cursor()

    # --------------------------------
    # INSERT INVOICE RECORDS
    # --------------------------------

    invoices = [
        (
            "INV10025",
            "ABC Technologies",
            125000,
            "INR",
            "Unpaid",
            "2026-12-15"
        ),
        (
            "INV10026",
            "XYZ Solutions",
            85000,
            "INR",
            "Paid",
            "2026-12-20"
        )
    ]

    cursor.executemany("""
        INSERT OR IGNORE INTO invoices
        VALUES (?, ?, ?, ?, ?, ?)
    """, invoices)

    # --------------------------------
    # INSERT PAYMENT RECORDS
    # --------------------------------

    payments = [
        (
            "PAY10025",
            "ABC Technologies",
            125000,
            "INR",
            "Cleared",
            "2026-12-20",
            "NEFT"
        ),
        (
            "PAY10026",
            "XYZ Solutions",
            75000,
            "INR",
            "Pending",
            "2026-12-22",
            "RTGS"
        )
    ]

    cursor.executemany("""
        INSERT OR IGNORE INTO payments
        VALUES (?, ?, ?, ?, ?, ?, ?)
    """, payments)

    # --------------------------------
    # INSERT SUPPLIER RECORDS
    # --------------------------------

    suppliers = [
        (
            "ABC",
            "ABC Technologies",
            "SUP1001",
            "Services",
            "Active",
            "Hyderabad",
            "India",
            "Net 30"
        ),
        (
            "XYZ",
            "XYZ Solutions",
            "SUP1002",
            "Software",
            "Active",
            "Bangalore",
            "India",
            "Net 45"
        )
    ]

    cursor.executemany("""
        INSERT OR IGNORE INTO suppliers
        VALUES (?, ?, ?, ?, ?, ?, ?, ?)
    """, suppliers)

    connection.commit()
    connection.close()

    print("Sample ERP records inserted successfully.")


if __name__ == "__main__":

    initialize_database()
    seed_database()
    