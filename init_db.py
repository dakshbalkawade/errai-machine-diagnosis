import csv
import sqlite3
from pathlib import Path

CSV_FILE = Path("data") / "ai4i2020.csv"
DB_FILE = Path("machines.db")

if not CSV_FILE.exists():
    raise SystemExit(f"Dataset not found: {CSV_FILE}")

# Read the original CSV file
with CSV_FILE.open(
    "r",
    newline="",
    encoding="utf-8-sig"
) as file:
    reader = csv.DictReader(file)
    rows = list(reader)

if not rows:
    raise SystemExit("Dataset is empty.")

# Create database connection
connection = sqlite3.connect(DB_FILE)

try:
    # Create table
    connection.execute("""
        CREATE TABLE IF NOT EXISTS machines (
            "UDI" INTEGER PRIMARY KEY,
            "Product ID" TEXT NOT NULL,
            "Type" TEXT NOT NULL CHECK ("Type" IN ('L', 'M', 'H')),
            "Air temperature [K]" REAL NOT NULL,
            "Process temperature [K]" REAL NOT NULL,
            "Rotational speed [rpm]" REAL NOT NULL,
            "Torque [Nm]" REAL NOT NULL,
            "Tool wear [min]" REAL NOT NULL,
            "Machine failure" INTEGER NOT NULL
                CHECK ("Machine failure" IN (0, 1)),
            "TWF" INTEGER NOT NULL CHECK ("TWF" IN (0, 1)),
            "HDF" INTEGER NOT NULL CHECK ("HDF" IN (0, 1)),
            "PWF" INTEGER NOT NULL CHECK ("PWF" IN (0, 1)),
            "OSF" INTEGER NOT NULL CHECK ("OSF" IN (0, 1)),
            "RNF" INTEGER NOT NULL CHECK ("RNF" IN (0, 1))
        )
    """)

    # Refresh imported records from the original CSV
    connection.execute("DELETE FROM machines")

    records = []

    for row in rows:
        record = (
            int(row["UDI"]),
            row["Product ID"],
            row["Type"],
            float(row["Air temperature [K]"]),
            float(row["Process temperature [K]"]),
            float(row["Rotational speed [rpm]"]),
            float(row["Torque [Nm]"]),
            float(row["Tool wear [min]"]),
            int(row["Machine failure"]),
            int(row["TWF"]),
            int(row["HDF"]),
            int(row["PWF"]),
            int(row["OSF"]),
            int(row["RNF"])
        )

        records.append(record)

    # Insert all records into SQLite
    connection.executemany("""
        INSERT INTO machines VALUES (
            ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?
        )
    """, records)

    connection.commit()

    # Verify imported data
    total = connection.execute(
        "SELECT COUNT(*) FROM machines"
    ).fetchone()[0]

    failures = connection.execute(
        'SELECT COUNT(*) FROM machines WHERE "Machine failure" = 1'
    ).fetchone()[0]

    print("\n========== DATABASE IMPORT ==========")
    print("Database:", DB_FILE)
    print("Records imported:", len(records))
    print("Records stored:", total)
    print("Machine failures:", failures)

    # Show one example record
    connection.row_factory = sqlite3.Row

    sample = connection.execute(
        "SELECT * FROM machines ORDER BY UDI LIMIT 1"
    ).fetchone()

    print("\nExample database record:")
    print(dict(sample))

    print("\nDatabase setup completed successfully!")

except Exception:
    connection.rollback()
    raise

finally:
    connection.close()