import csv
from pathlib import Path
from collections import Counter

# Dataset location
file_path = Path("data") / "ai4i2020.csv"

if not file_path.exists():
    print("ERROR: Dataset file not found:", file_path)
    raise SystemExit(1)

# Read the CSV file
with file_path.open("r", newline="", encoding="utf-8-sig") as file:
    reader = csv.DictReader(file)

    columns = reader.fieldnames
    rows = list(reader)

if not columns:
    print("ERROR: CSV file has no column headers.")
    raise SystemExit(1)

failure_columns = ["TWF", "HDF", "PWF", "OSF", "RNF"]

required_columns = ["UDI", "Machine failure"] + failure_columns

missing_columns = [
    col for col in required_columns if col not in columns
]

if missing_columns:
    print("ERROR: Required columns missing:", missing_columns)
    raise SystemExit(1)


def is_one(row, column):
    return (row.get(column) or "").strip() == "1"


print("\n========== DATASET OVERVIEW ==========")
print("Total rows:", len(rows))
print("Total columns:", len(columns))
print("Column names:")

for column in columns:
    print("-", column)


# Check missing values
print("\n========== MISSING VALUES ==========")

for column in columns:
    missing = sum(
        1 for row in rows
        if row.get(column) is None or row[column].strip() == ""
    )
    print(f"{column}: {missing}")


# Check duplicate IDs
print("\n========== DUPLICATE IDs ==========")

id_counts = Counter(row["UDI"] for row in rows)

duplicate_ids = {
    uid: count for uid, count in id_counts.items()
    if count > 1
}

print("Number of duplicate IDs:", len(duplicate_ids))

if duplicate_ids:
    print("Duplicate ID details:", duplicate_ids)


# Count machine failures
print("\n========== FAILURE COUNTS ==========")

machine_failures = sum(
    is_one(row, "Machine failure") for row in rows
)

print("Machine failures:", machine_failures)
print("Normal readings:", len(rows) - machine_failures)

for column in failure_columns:
    count = sum(is_one(row, column) for row in rows)
    print(f"{column}: {count}")


# Check rows where overall and failure-mode labels disagree
print("\n========== LABEL INCONSISTENCIES ==========")

mismatches = []

for row in rows:
    overall_failure = is_one(row, "Machine failure")

    active_failures = [
        column for column in failure_columns
        if is_one(row, column)
    ]

    if overall_failure != bool(active_failures):
        mismatches.append(
            (row["UDI"], overall_failure, active_failures)
        )

print("Total mismatched rows:", len(mismatches))

for uid, overall, active in mismatches:
    print(
        f"UDI: {uid} | Machine failure: {int(overall)}"
        f" | Active failure labels: {active}"
    )


# Check rows having more than one failure mode
print("\n========== MULTIPLE FAILURE LABELS ==========")

multiple_failures = []

for row in rows:
    active = [
        column for column in failure_columns
        if is_one(row, column)
    ]

    if len(active) > 1:
        multiple_failures.append((row["UDI"], active))

print("Rows with multiple failure labels:", len(multiple_failures))

for uid, active in multiple_failures:
    print(f"UDI: {uid} | Labels: {active}")


print("\n========== ANALYSIS COMPLETED ==========")