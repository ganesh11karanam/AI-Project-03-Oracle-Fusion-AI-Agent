from fusion_backend.database import get_connection

connection = get_connection()
cursor = connection.cursor()

tables = ["invoices", "payments", "suppliers"]

for table in tables:

    print(f"\n--- {table.upper()} ---")

    cursor.execute(f"SELECT * FROM {table}")

    records = cursor.fetchall()

    print(f"Total records: {len(records)}")

    for record in records:
        print(dict(record))

connection.close()