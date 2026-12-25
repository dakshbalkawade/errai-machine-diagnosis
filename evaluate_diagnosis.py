
import csv
import json
from pathlib import Path

from diagnosis import diagnose_machine


DATA_FILE = Path(__file__).parent / "data" / "ai4i2020.csv"

REPORT_FILE = Path(__file__).parent / "evaluation_results.txt"

MISMATCH_FILE = Path(__file__).parent / "diagnosis_mismatches.csv"

# These failure modes have deterministic sensor conditions.
DETERMINISTIC_MODES = ["HDF", "PWF", "OSF"]

# TWF and RNF are not included in deterministic matching.
ALL_FAILURE_MODES = ["TWF", "HDF", "PWF", "OSF", "RNF"]


def is_one(value):
    return str(value).strip() == "1"


def format_labels(labels):
    return ", ".join(sorted(labels)) if labels else "None"


def main():

    if not DATA_FILE.exists():
        raise FileNotFoundError(
            f"Dataset not found: {DATA_FILE}"
        )

    metrics = {
        mode: {
            "TP": 0,
            "FP": 0,
            "FN": 0,
            "TN": 0
        }
        for mode in DETERMINISTIC_MODES
    }

    rows_evaluated = 0
    exact_matches = 0
    exact_mismatches = 0

    parent_label_mismatches = []

    mismatch_details = []

    twf_count = 0
    rnf_count = 0

    with DATA_FILE.open(
        "r",
        newline="",
        encoding="utf-8-sig"
    ) as file:

        reader = csv.DictReader(file)

        for row in reader:

            rows_evaluated += 1

            # Generate diagnosis without using dataset labels.
            result = diagnose_machine(row)

            predicted = {
                cause["code"]
                for cause in result["causes"]
            }

            actual = {
                mode
                for mode in DETERMINISTIC_MODES
                if is_one(row[mode])
            }

            # Compare each deterministic failure type.
            for mode in DETERMINISTIC_MODES:

                predicted_positive = mode in predicted
                actual_positive = is_one(row[mode])

                if predicted_positive and actual_positive:
                    metrics[mode]["TP"] += 1

                elif predicted_positive and not actual_positive:
                    metrics[mode]["FP"] += 1

                elif not predicted_positive and actual_positive:
                    metrics[mode]["FN"] += 1

                else:
                    metrics[mode]["TN"] += 1

            # Check whether all three deterministic labels
            # agree for this complete machine reading.
            if predicted == actual:

                exact_matches += 1

            else:

                exact_mismatches += 1

                mismatch_details.append({
                    "UDI": row["UDI"],
                    "Actual labels": format_labels(actual),
                    "Predicted labels": format_labels(predicted)
                })

            # Count original TWF and RNF labels separately.
            if is_one(row["TWF"]):
                twf_count += 1

            if is_one(row["RNF"]):
                rnf_count += 1

            # Check consistency of overall failure label
            # against the five individual failure labels.
            active_labels = [
                mode
                for mode in ALL_FAILURE_MODES
                if is_one(row[mode])
            ]

            overall_failure = is_one(row["Machine failure"])

            if overall_failure != bool(active_labels):

                parent_label_mismatches.append({
                    "UDI": row["UDI"],
                    "Machine failure": int(overall_failure),
                    "Active labels": format_labels(active_labels)
                })

    # Build the report.
    report = []

    report.append("MACHINE DIAGNOSIS EVALUATION")
    report.append("=" * 45)

    report.append(f"Total rows evaluated: {rows_evaluated}")

    report.append("")
    report.append("DETERMINISTIC FAILURE COMPARISON")
    report.append("-" * 45)

    for mode in DETERMINISTIC_MODES:

        values = metrics[mode]

        matches = values["TP"] + values["TN"]
        mismatches = values["FP"] + values["FN"]

        report.append(f"\n{mode}")

        report.append(f"True positives:  {values['TP']}")
        report.append(f"False positives: {values['FP']}")
        report.append(f"False negatives: {values['FN']}")
        report.append(f"True negatives:  {values['TN']}")

        report.append(f"Matches: {matches}")
        report.append(f"Mismatches: {mismatches}")

    report.append("")
    report.append("EXACT ROW-LEVEL COMPARISON")
    report.append("-" * 45)

    report.append(f"Exact matches: {exact_matches}")
    report.append(f"Exact mismatches: {exact_mismatches}")

    report.append("")
    report.append("ORIGINAL PARENT-LABEL CONSISTENCY")
    report.append("-" * 45)

    report.append(
        "Machine failure vs five failure-mode labels: "
        f"{len(parent_label_mismatches)} mismatches"
    )

    report.append("")
    report.append("EXCLUDED FROM DETERMINISTIC COMPARISON")
    report.append("-" * 45)

    report.append(f"TWF labels in dataset: {twf_count}")
    report.append(f"RNF labels in dataset: {rnf_count}")

    report.append(
        "TWF is not treated as confirmed from tool wear alone."
    )

    report.append(
        "RNF cannot be inferred from sensor readings."
    )

    report.append("")
    report.append("INTERPRETATION")
    report.append("-" * 45)

    report.append(
        "A match means the predicted and recorded labels "
        "agree for the compared deterministic failure types."
    )

    report.append(
        "A mismatch means at least one deterministic "
        "failure label differs."
    )

    report.append(
        "These results measure agreement with the dataset, "
        "not real-world diagnostic accuracy."
    )

    # Show a few mismatch examples.
    report.append("")
    report.append("FIRST 20 DETERMINISTIC MISMATCHES")
    report.append("-" * 45)

    for item in mismatch_details[:20]:

        report.append(
            f"UDI {item['UDI']} | "
            f"Actual: {item['Actual labels']} | "
            f"Predicted: {item['Predicted labels']}"
        )

    # Show original parent-label disagreements.
    report.append("")
    report.append("PARENT-LABEL MISMATCH EXAMPLES")
    report.append("-" * 45)

    for item in parent_label_mismatches[:20]:

        report.append(
            f"UDI {item['UDI']} | "
            f"Machine failure: {item['Machine failure']} | "
            f"Labels: {item['Active labels']}"
        )

    report_text = "\n".join(report)

    # Save report.
    REPORT_FILE.write_text(
        report_text,
        encoding="utf-8"
    )

    # Save all deterministic mismatch records.
    with MISMATCH_FILE.open(
        "w",
        newline="",
        encoding="utf-8"
    ) as file:

        writer = csv.DictWriter(
            file,
            fieldnames=[
                "UDI",
                "Actual labels",
                "Predicted labels"
            ]
        )

        writer.writeheader()
        writer.writerows(mismatch_details)

    print(report_text)

    print("\n========================================")
    print("Evaluation completed.")
    print(f"Report saved: {REPORT_FILE.name}")
    print(f"Mismatch details saved: {MISMATCH_FILE.name}")


if __name__ == "__main__":
    main()
