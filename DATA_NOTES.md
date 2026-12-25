# Dataset Investigation – AI4I 2020

## 1. Dataset Overview

Dataset: AI4I 2020 Predictive Maintenance Dataset  
Source: UCI Machine Learning Repository

- Total records: 10,000
- Total columns: 14
- Missing values: 0
- Duplicate UDI values: 0

The dataset contains machine sensor readings such as temperature, rotational speed, torque and tool wear.

## 2. Machine Failure Summary

| Category | Count |
|---|---:|
| Normal readings | 9,661 |
| Machine failures | 339 |
| Total | 10,000 |

Overall machine failure rate: 3.39%.

## 3. Failure Type Counts

| Failure Type | Count |
|---|---:|
| TWF | 46 |
| HDF | 115 |
| PWF | 95 |
| OSF | 98 |
| RNF | 19 |

The failure-type counts add up to 373 because some machine readings contain multiple failure labels.

## 4. Label Inconsistencies

We found 27 rows where the overall `Machine failure` label disagrees with the five individual failure labels.

### Case A

18 rows have `Machine failure = 0` but `RNF = 1`.

UDI: 1222, 1303, 1749, 2073, 2560, 3066, 3453, 5472, 5490, 5496, 5510, 5554, 5640, 6092, 6914, 6961, 7489, 7869.

### Case B

9 rows have `Machine failure = 1` but all five individual failure labels are 0.

UDI: 1438, 2750, 4045, 4685, 5537, 5942, 6479, 8507, 9016.

The original records were not modified.

## 5. Multiple Failure Labels

We identified 24 rows with more than one failure type recorded:

- 23 rows have two failure labels.
- 1 row has three failure labels.

Example: UDI 5910 has TWF, PWF and OSF.

These records may represent multiple failure conditions in a single machine reading.

## 6. Diagnosis Evaluation

We implemented a Python rule-based diagnosis function using documented engineering conditions. The diagnosis was compared with the original dataset labels for HDF, PWF and OSF.

| Failure Type | Matches | Mismatches |
|---|---:|---:|
| HDF | 9,988 | 12 |
| PWF | 10,000 | 0 |
| OSF | 10,000 | 0 |

Exact row-level matches across the three deterministic failure types: 9,988.  
Exact row-level mismatches: 12.  
Dataset-label agreement: 99.88%.

This figure measures agreement with the dataset labels, not real-world diagnostic accuracy.

## 7. Investigation of HDF Mismatches

We inspected all 12 HDF mismatch records.

UDI values: 3237, 3761, 3794, 3807, 3830, 4079, 4120, 4121, 4122, 4212, 4226, 4779.

All 12 records have the following values in the published CSV:

- Displayed temperature difference: 8.6 K
- Rotational speed: below 1380 RPM
- Original HDF label: 1

The documented HDF temperature condition is strictly below 8.6 K. A value at the 8.6 K boundary does not satisfy that strict condition.

The CSV stores the temperature readings to one decimal place. The exact values before rounding and the exact process used to assign the original labels are not available in this file. Therefore, we cannot confirm the definitive reason for the 12 label disagreements.

The diagnosis code uses `math.isclose()` to treat a computed temperature difference numerically equal to 8.6 as being at the boundary, rather than accidentally treating a tiny floating-point representation difference as below the limit. This is a boundary-handling safeguard in our implementation; it is not proof of why the original dataset labels differ.

The original dataset labels and documented threshold were preserved.

## 8. Treatment of TWF and RNF

TWF is not treated as a confirmed failure using tool wear alone because the actual trigger is randomly selected within the documented range.

RNF cannot be inferred from sensor readings using the documented engineering conditions.

Both labels are excluded from the deterministic HDF/PWF/OSF comparison.

## 9. Automated Testing

Both automated test files were run successfully on the local Windows setup:

- Diagnosis tests (`py test_diagnosis.py`): 16 passed, 0 failed.
- API tests (`py -m unittest -v test_app.py`): 7 passed, 0 failed.
- Total: 23 passed, 0 failed.

Tests include normal readings, failure detection, exact threshold values, product-specific limits, invalid input, API filtering, valid UDI search, invalid UDI and unknown UDI handling.

## 10. Conclusion

The dataset contains 10,000 records with no missing values or duplicate UDI values. We identified 339 overall machine failures, 27 parent-label inconsistencies and 24 rows with multiple failure-type labels.

The rule-based diagnosis matched 9,988 of 10,000 records for the three deterministic failure types. The 12 HDF boundary disagreements were inspected and documented without changing the original data or claiming an unverified explanation.

## 11. Source

UCI Machine Learning Repository: https://archive.ics.uci.edu/dataset/601/ai4i
