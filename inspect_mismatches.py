import csv
import math
from pathlib import Path

from diagnosis import diagnose_machine


BASE_DIR = Path(__file__).resolve().parent
DATA_FILE = BASE_DIR / "data" / "ai4i2020.csv"
MISMATCH_FILE = BASE_DIR / "diagnosis_mismatches.csv"


def main():
    if not DATA_FILE.exists():
        raise FileNotFoundError(f"Dataset not found: {DATA_FILE}")

    if not MISMATCH_FILE.exists():
        raise FileNotFoundError(f"Mismatch report not found: {MISMATCH_FILE}")

    target_ids = set()

    with MISMATCH_FILE.open("r", newline="", encoding="utf-8") as file:
        reader = csv.DictReader(file)

        for item in reader:
            actual_labels = item["Actual labels"].split(", ")
            predicted_labels = item["Predicted labels"].split(", ")

            if "HDF" in actual_labels and "HDF" not in predicted_labels:
                target_ids.add(item["UDI"])

    print("\n========== HDF MISMATCH INVESTIGATION ==========")
    print("Records to inspect:", len(target_ids))

    inspected = 0

    with DATA_FILE.open("r", newline="", encoding="utf-8-sig") as file:
        reader = csv.DictReader(file)

        for row in reader:
            if row["UDI"] not in target_ids:
                continue

            inspected += 1
            air_temp = float(row["Air temperature [K]"])
            process_temp = float(row["Process temperature [K]"])
            speed = float(row["Rotational speed [rpm]"])
            difference = process_temp - air_temp

            # Reuse the real diagnosis function so this investigation
            # applies exactly the same boundary handling as the app.
            result = diagnose_machine(row)
            predicted_codes = {
                cause["code"] for cause in result["causes"]
            }
            hdf_predicted = "HDF" in predicted_codes
            at_temperature_boundary = math.isclose(
                difference,
                8.6,
                rel_tol=0.0,
                abs_tol=1e-9,
            )

            print(f"\nUDI: {row['UDI']}")
            print("Air temperature:", air_temp, "K")
            print("Process temperature:", process_temp, "K")
            print("Temperature difference:", round(difference, 4), "K")
            print("At 8.6 K boundary (math.isclose):", at_temperature_boundary)
            print("Rotational speed:", speed, "RPM")
            print("Original HDF label:", row["HDF"])
            print("HDF returned by diagnose_machine():", hdf_predicted)

    print("\nRecords inspected:", inspected)
    print(
        "Note: the CSV stores temperature values to one decimal place. "
        "The exact pre-rounded values and original label-generation details "
        "are not available here, so this report does not claim a definite "
        "cause for the label disagreements."
    )
    print("\n========== INVESTIGATION COMPLETED ==========")


if __name__ == "__main__":
    main()
