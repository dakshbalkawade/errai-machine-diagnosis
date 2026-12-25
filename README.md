# Machine Failure Diagnosis System

## 1. Project Overview

The Machine Failure Diagnosis System is a small web application that helps an engineer investigate machine readings and understand possible reasons for a failure.

It uses the AI4I 2020 Predictive Maintenance Dataset from the UCI Machine Learning Repository. The project uses documented engineering rules rather than a trained machine-learning model. It shows the sensor values and rule evidence used for each diagnosis.

## 2. Technologies Used

- Python: diagnosis logic and backend processing
- SQLite: local storage for machine readings
- Flask: backend and API routes
- HTML and CSS: webpage structure and styling
- JavaScript: frontend interactions and API requests
- Python `unittest`: automated tests

## 3. Features

- Import the 10,000 dataset records into a local SQLite database.
- Inspect missing values, duplicate IDs and inconsistencies in failure labels.
- List machines marked as failed in the original dataset.
- Search for a machine directly by its UDI, including machines not marked as failed.
- Filter the failure list by TWF, HDF, PWF, OSF or RNF label.
- View sensor readings, original dataset labels and rule-based diagnosis results.
- Read a plain-English explanation of the diagnosis, including relevant values and limits.
- Handle invalid and unknown machine IDs.
- Compare selected rule-based diagnoses with the original dataset labels.

**Filter note:** the `ALL` view lists records where `Machine failure = 1`. A specific failure-type filter checks that individual label directly. This keeps records visible when an individual label disagrees with the overall `Machine failure` flag.

## 4. Project Structure

```text
errai-machine-diagnosis/
|
|-- data/
|   `-- ai4i2020.csv
|
|-- templates/
|   `-- index.html
|
|-- .gitignore
|-- AI_LOG.md
|-- DATA_NOTES.md
|-- README.md
|-- app.py
|-- diagnosis.py
|-- diagnosis_mismatches.csv
|-- evaluate_diagnosis.py
|-- evaluation_results.txt
|-- init_db.py
|-- inspect_data.py
|-- inspect_mismatches.py
|-- test_app.py
`-- test_diagnosis.py
```

`machines.db` is generated locally by `init_db.py` and is excluded from Git. The downloaded `data/dataset.zip`, Python cache files and virtual environments are also excluded. The CSV file used by the project is included in the repository.

## 5. Dataset

**Dataset:** AI4I 2020 Predictive Maintenance Dataset  
**Source:** [UCI Machine Learning Repository](https://archive.ics.uci.edu/dataset/601/ai4i)

The dataset contains 10,000 records and 14 columns. Important sensor measurements include:

- Air temperature
- Process temperature
- Rotational speed
- Torque
- Tool wear

It also contains an overall machine-failure label and five individual failure-type labels.

## 6. Diagnosis Approach

The `diagnose_machine(reading)` function checks the sensor values against documented conditions.

### Heat Dissipation Failure (HDF)

- Process temperature minus air temperature is below 8.6 K.
- Rotational speed is below 1380 RPM.
- Both conditions must be met.

### Power Failure (PWF)

Power is calculated as:

`Power = Torque x (2 x pi x RPM / 60)`

A PWF condition is identified when calculated power is below 3500 W or above 9000 W.

### Overstrain Failure (OSF)

Wear load is calculated as:

`Wear Load = Tool Wear x Torque`

The product-specific limits are:

- L: 11000 minNm
- M: 12000 minNm
- H: 13000 minNm

### Tool Wear Failure (TWF)

The documented trigger is randomly selected within the 200–240 minute tool-wear range. Tool wear alone cannot confirm that the random trigger caused an actual failure, so the application reports this as a possible cause rather than a confirmed one.

### Random Failure (RNF)

RNF cannot be inferred from the available sensor readings using the documented deterministic rules. The application reports this limitation instead of inventing a cause.

## 7. Installation and Setup (Windows CMD)

### Requirements

- Python 3
- Git (to clone the repository)
- Flask

SQLite is included with Python.

### Step 1: Download the project

Open Command Prompt and run:

```cmd
git clone https://github.com/dakshbalkawade/errai-machine-diagnosis.git
cd /d errai-machine-diagnosis
```

If the project folder is already on your computer, open CMD in that folder instead.

### Step 2: Install Flask

```cmd
py -m pip install Flask
```

### Step 3: Create the local database

The CSV file is included in `data/ai4i2020.csv`. Create the SQLite database by running:

```cmd
py init_db.py
```

This creates `machines.db` locally and imports the dataset records. The database file is not committed to Git.

### Step 4: Run the automated tests

```cmd
py -m unittest -v test_app.py
py test_diagnosis.py
```

The API test file contains 7 tests. The diagnosis test file contains 16 tests. In the latest local run for this feature update, all 23 tests passed (7 API tests and 16 diagnosis tests).

### Step 5: Start the application

```cmd
py app.py
```

Keep the CMD window open while using the application. Open this address in your browser:

```text
http://127.0.0.1:5000/
```

Press `Ctrl+C` in the CMD window to stop the development server.

## 8. API Endpoints

### List failed machines

```http
GET /api/failures
```

Returns the machines where the original `Machine failure` label is 1.

### Filter by an individual failure label

```http
GET /api/failures?type=HDF
```

Replace `HDF` with `TWF`, `PWF`, `OSF` or `RNF`. Use `ALL` (or omit the `type` parameter) for the overall failed-machine list. An invalid filter returns HTTP 400.

### Get a machine by UDI and generate its diagnosis

```http
GET /api/diagnosis/51
```

Returns the machine's sensor readings, original failure labels and rule-based diagnosis. This endpoint can also retrieve a machine whose overall failure label is 0.

### Error handling

- 400: invalid machine ID or failure filter
- 404: UDI does not exist
- 422: machine data cannot be used for diagnosis
- 500: database or server error

## 9. Testing

Run the API tests:

```cmd
py -m unittest -v test_app.py
```

These 7 tests cover the failure-list endpoint, failure-type filtering, invalid filters, UDI search for a normal machine, and invalid or unknown UDIs.

Run the diagnosis tests:

```cmd
py test_diagnosis.py
```

These 16 tests cover normal readings, failure conditions, exact threshold values, product-specific limits and invalid inputs.

Latest local verification for the feature update: **23 tests passed, 0 failed**. These tests check the implemented application behaviour; they do not prove real-world diagnostic accuracy.

## 10. Dataset Evaluation

Run the dataset comparison:

```cmd
py evaluate_diagnosis.py
```

The evaluation compares HDF, PWF and OSF predictions with the original dataset labels.

| Failure Type | Matches | Mismatches |
|---|---:|---:|
| HDF | 9988 | 12 |
| PWF | 10000 | 0 |
| OSF | 10000 | 0 |

Exact row-level matches across these three deterministic failure types: 9,988 out of 10,000. This is 99.88% agreement with the dataset labels, not proven real-world accuracy. TWF and RNF are excluded from this deterministic comparison because the available sensor readings do not establish those random events.

The evaluation creates or updates:

- `evaluation_results.txt`
- `diagnosis_mismatches.csv`

## 11. Data Investigation Findings

The initial dataset investigation found:

- 10,000 records and 14 columns.
- No missing values.
- No duplicate UDI values.
- 339 overall machine failures.
- 27 disagreements between the overall failure label and individual failure labels.
- 24 records with multiple failure-type labels.

The 12 HDF boundary disagreements were inspected and documented in `DATA_NOTES.md`. The original dataset was not modified.

## 12. Limitations and Next Steps

### Current limitations

- Random failures cannot be inferred from the available sensor readings.
- Tool wear alone cannot confirm an actual TWF event.
- The diagnosis rules cover documented conditions, not every possible machine fault.
- Dataset-label agreement does not guarantee real-world diagnostic accuracy.
- The application is a small local demonstration, not a production monitoring system.

### Possible next steps

- Add more sensor visualisations over time.
- Add more test cases using additional machine scenarios.
- Improve the explanation and comparison interface.
- Support additional machine datasets.
- Review the code and practise making small changes without AI assistance.

## 13. AI Usage

AI tools were used to help understand the dataset, draft and review implementation code, explain concepts and suggest tests. The AI usage record, checks performed and lessons from the work are documented in `AI_LOG.md`.

## 14. Conclusion

This project demonstrates a small machine-failure investigation workflow using sensor readings, documented engineering conditions, SQLite and Flask. It focuses on showing the evidence behind a result and identifying uncertainty rather than forcing a diagnosis when the available information is insufficient.
