
import csv
from pathlib import Path

DATA_FILE = Path("data") / "ai4i2020.csv"
MISMATCH_FILE = Path("diagnosis_mismatches.csv")


def main():

    if not DATA_FILE.exists():
        print("Dataset file not found.")
        return

    if not MISMATCH_FILE.exists():
        print("Mismatch report not found.")
        return

    target_ids = set()

    with MISMATCH_FILE.open(
        "r", newline="", encoding="utf-8"
    ) as file:

        reader = csv.DictReader(file)

        for row in reader:

            actual = row["Actual labels"].split(", ")

            predicted = row["Predicted labels"].split(", ")

            if "HDF" in actual and "HDF" not in predicted:
                target_ids.add(row["UDI"])

    print("\n========== HDF MISMATCH INVESTIGATION ==========")
    print("Records to inspect:", len(target_ids))

    with DATA_FILE.open(
        "r", newline="", encoding="utf-8-sig"
    ) as file:

        reader = csv.DictReader(file)

        for row in reader:

            if row["UDI"] not in target_ids:
                continue

            air = float(row["Air temperature [K]"])
            process = float(row["Process temperature [K]"])
            speed = float(row["Rotational speed [rpm]"])

            difference = process - air

            hdf_rule = difference < 8.6 and speed < 1380

            print("\nUDI:", row["UDI"])
            print("Air temperature:", air)
            print("Process temperature:", process)
            print("Temperature difference:", round(difference, 4))
            print("Rotational speed:", speed)
            print("Original HDF label:", row["HDF"])
            print("Our HDF condition:", hdf_rule)

    print("\n========== INVESTIGATION COMPLETED ==========")


if __name__ == "__main__":
    main()
