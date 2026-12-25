

\# Machine Failure Diagnosis System



\## 1. Project Overview



The Machine Failure Diagnosis System is a small web application

that helps engineers investigate possible reasons for machine

failures using sensor readings.



The project uses the AI4I 2020 Predictive Maintenance Dataset

from the UCI Machine Learning Repository.



The main objective is to identify possible failure causes

and display the supporting evidence behind each diagnosis.



This project uses rule-based diagnosis instead of a trained

machine learning model.



\## 2. Technologies Used



\- Python: Diagnosis logic and backend processing

\- SQLite: Store machine readings

\- Flask: Create backend APIs

\- HTML: Webpage structure

\- CSS: Basic webpage styling

\- JavaScript: Connect the frontend with backend APIs

\- Python unittest: Automated testing



\## 3. Project Features



\- Import 10,000 machine readings into SQLite.

\- Inspect missing values, duplicate IDs and failure labels.

\- Identify inconsistencies in the original dataset.

\- Diagnose machines using documented engineering conditions.

\- Display sensor readings and supporting evidence.

\- List machines marked as failed.

\- Handle invalid and missing machine IDs.

\- Compare diagnosis results with original dataset labels.



\## 4. Project Structure



```text

errai-machine-diagnosis/

│

├── data/

│   ├── ai4i2020.csv

│   └── dataset.zip

│

├── templates/

│   └── index.html

│

├── inspect\_data.py

├── diagnosis.py

├── init\_db.py

├── machines.db

├── app.py

├── test\_diagnosis.py

├── evaluate\_diagnosis.py

├── inspect\_mismatches.py

├── evaluation\_results.txt

├── diagnosis\_mismatches.csv

├── DATA\_NOTES.md

└── README.md

```



\## 5. Dataset



Dataset: AI4I 2020 Predictive Maintenance Dataset



Source:

https://archive.ics.uci.edu/dataset/601/ai4i



The dataset contains 10,000 machine readings and

14 columns.



Important sensor measurements include:



\- Air temperature

\- Process temperature

\- Rotational speed

\- Torque

\- Tool wear



The dataset also contains an overall machine failure

label and five individual failure-type labels.



\## 6. Diagnosis Approach



The diagnosis function checks documented engineering

conditions.



\### Heat Dissipation Failure (HDF)



\- Temperature difference below 8.6 K.

\- Rotational speed below 1380 RPM.



Both conditions must be satisfied.



\### Power Failure (PWF)



Power is calculated using:



Power = Torque × (2 × pi × RPM / 60)



Failure is identified when power is below 3500 W

or above 9000 W.



\### Overstrain Failure (OSF)



Wear load is calculated using:



Wear Load = Tool Wear × Torque



The product-specific limits are:



\- L: 11000 minNm

\- M: 12000 minNm

\- H: 13000 minNm



\### Tool Wear Failure (TWF)



The documented random trigger occurs within

the 200–240 minute tool-wear range.



Tool wear alone is not treated as confirmation

of an actual failure.



\### Random Failure (RNF)



Random failures cannot be determined from

sensor readings using the implemented rules.



The system reports these limitations instead

of making unsupported predictions.



\## 7. Installation and Setup



\### Requirements



\- Python 3

\- Flask

\- Windows CMD



SQLite is included with Python.



\### Step 1: Open the project folder



```cmd

cd /d "%USERPROFILE%\\errai-machine-diagnosis"

```



\### Step 2: Install Flask



```cmd

py -m pip install Flask

```



\### Step 3: Prepare the dataset



The original dataset should be available at:



```text

data/ai4i2020.csv

```



The dataset can be downloaded from the official

UCI repository if it is not already present.



\### Step 4: Create the database



```cmd

py init\_db.py

```



This imports all dataset readings into SQLite.



\### Step 5: Start the application



```cmd

py app.py

```



Open the following address in a browser:



http://127.0.0.1:5000/



\## 8. API Endpoints



\### List failed machines



```http

GET /api/failures

```



Returns machines whose original Machine Failure

label is 1.



\### Get an individual machine diagnosis



```http

GET /api/diagnosis/25

```



Returns sensor readings, original failure labels

and the rule-based diagnosis.



\### Error handling



\- 400: Invalid machine ID

\- 404: Machine ID not found

\- 500: Database or server error



\## 9. Testing



Run the automated diagnosis tests:



```cmd

py test\_diagnosis.py

```



The current test suite contains 16 test methods.

All 16 passed in the recorded test run.



Tests cover normal readings, failure conditions,

threshold boundaries, product-specific limits

and invalid inputs.



\## 10. Dataset Evaluation



Run the comparison:



```cmd

py evaluate\_diagnosis.py

```



The evaluation compares HDF, PWF and OSF predictions

with the original dataset labels.



Recorded evaluation results:



| Failure Type | Matches | Mismatches |

|---|---:|---:|

| HDF | 9988 | 12 |

| PWF | 10000 | 0 |

| OSF | 10000 | 0 |



Exact row-level matches: 9988 out of 10000.



Dataset-label agreement: 99.88%.



This measures agreement with the dataset labels

and does not represent proven real-world accuracy.



The evaluation creates:



\- evaluation\_results.txt

\- diagnosis\_mismatches.csv



\## 11. Data Investigation Findings



The initial dataset investigation found:



\- 10000 records.

\- 14 columns.

\- No missing values.

\- No duplicate UDI values.

\- 339 overall machine failures.

\- 27 disagreements between the overall failure

&#x20; label and individual failure labels.

\- 24 records with multiple failure-type labels.



The 12 HDF boundary disagreements were investigated

and documented in DATA\_NOTES.md.



The original dataset was not modified.



\## 12. Limitations and Future Improvements



\### Current Limitations



\- Random failures cannot be inferred from sensor readings.

\- Tool wear alone cannot confirm a TWF event.

\- The rules are based on documented conditions.

\- Dataset-label agreement does not guarantee

&#x20; real-world diagnostic accuracy.

\- The application is intended as a small demonstration

&#x20; and is not a production monitoring system.



\### Possible Future Improvements



\- Add more detailed sensor visualizations.

\- Improve the diagnosis comparison interface.

\- Add support for additional machine datasets.

\- Add more test cases using real machine scenarios.

\- Improve the application's user interface.



\## 13. AI Usage



AI tools were used to assist with understanding

the dataset, explaining implementation concepts,

reviewing code and suggesting tests.



AI assistance and verification details are

documented separately in AI\_LOG.md.



The project decisions, results and limitations

were reviewed during development.



\## 14. Conclusion



This project demonstrates a basic machine failure

investigation workflow using sensor readings,

documented engineering conditions, SQLite and Flask.



It focuses on explainable results and supporting

evidence rather than making predictions without

sufficient information.



