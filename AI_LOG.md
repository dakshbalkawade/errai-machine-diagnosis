# AI_LOG.md

## AI Usage During Development

I used ChatGPT extensively as a coding and learning assistant during this assignment. It helped interpret the dataset, propose implementation choices, and draft substantial parts of the Python diagnosis logic, Flask backend, frontend JavaScript, tests and documentation. I did not independently write every part of the submitted code. I am responsible for reviewing and being able to explain the code I submit.

I ran the scripts, tests and web application on my own computer, checked the observed results, and recorded limitations rather than treating AI suggestions as automatically correct.

## 1. AI Usage Record

| Step | Tool | What I asked | What I kept or changed | How I checked it |
|---|---|---|---|---|
| Dataset Investigation | ChatGPT | Help me understand the dataset structure and identify useful checks. | Used a Python script to inspect columns, missing values, duplicate IDs and failure labels. | Ran it on the original CSV and reviewed the counts and suspicious UDI records. |
| Data Analysis | ChatGPT | Explain how to interpret multiple failure labels and disagreements. | Kept the original records unchanged and documented the inconsistencies separately. | Checked the 27 disagreements and 24 records with multiple failure labels in the output. |
| Diagnosis Logic | ChatGPT | Help translate documented engineering conditions into Python rules. | Used separate checks for HDF, PWF and OSF. Kept TWF as a possible cause because sensor readings alone cannot confirm the random trigger. | Checked example calculations and ran the diagnosis tests, including exact threshold cases. |
| Database and API | ChatGPT | Help design and explain data storage and Flask API code. | Used SQLite for local storage and Flask routes to retrieve machine records and diagnoses. | Confirmed that 10,000 records were imported and checked successful, invalid and missing-UDI requests. |
| Frontend | ChatGPT | Help connect diagnosis results to a simple browser interface. | Used HTML, CSS and JavaScript to display readings, original labels and supporting evidence. | Ran the app locally and checked different machine records in the browser. |
| Machine Search and Filters | ChatGPT | Help add direct UDI search, failure-type filters and plain-English diagnosis explanations. | Added a UDI lookup that can also retrieve a normal machine, filters for TWF/HDF/PWF/OSF/RNF, and explanation text alongside diagnosis evidence. | Ran all 7 API tests, checked the 16 diagnosis tests again, and manually tried search and filters in the browser. |
| Testing | ChatGPT | Suggest tests for normal readings, failure conditions and threshold boundaries. | Kept diagnosis tests and added a separate API test file. | Ran `py -m unittest -v test_app.py` (7 passed) and `py test_diagnosis.py` (16 passed). |
| Evaluation | ChatGPT | Help compare diagnosis output with the original dataset labels. | Used separate evaluation and mismatch-investigation scripts. Kept TWF and RNF out of the deterministic comparison. | Evaluated all 10,000 records and inspected the 12 HDF mismatch records individually. |

## 2. Where did AI give something wrong or misleading, and how did I notice?

An early explanation of the HDF mismatches focused too confidently on floating-point precision.

I inspected the 12 records separately. Their displayed temperature difference is 8.6 K, their rotational speed is below 1380 RPM, and their original HDF label is 1. The documented rule says the temperature difference must be below 8.6 K. I kept the strict documented boundary instead of changing the threshold just to increase the match count.

The CSV stores temperature values to one decimal place. The exact values before rounding, and the exact reason the original labels were assigned at this boundary, cannot be confirmed from the available CSV. I therefore recorded these as boundary disagreements and did not claim a definite cause. I also corrected the mismatch-inspection script to call the same `diagnose_machine()` function used by the evaluator, instead of repeating a simplified condition that could give a different result.

I checked other important conditions with example calculations and automated tests rather than relying only on suggested code.

## 3. Which part did I write or decide without AI, and why?

I did not independently write all of the implementation code. ChatGPT drafted substantial parts of the code, and I used its help to make the application and tests. My hands-on work included setting up the project on Windows, downloading and inspecting the dataset, running the scripts and commands, checking the SQLite database, running the automated tests, and checking the application in the browser.

I reviewed and retained several project decisions:

- Keeping the original dataset unchanged so the investigation remains traceable.
- Using SQLite because this is a small local project and does not need a separate database server.
- Keeping the diagnosis rule-based instead of adding an unnecessary trained model.
- Showing supporting evidence rather than displaying only a failure name.
- Reporting uncertainty for TWF and RNF instead of forcing a diagnosis from insufficient readings.
- Keeping the documented HDF threshold unchanged even though 12 dataset records did not match the rule at the displayed boundary.

I still need to build stronger independent coding ability. I am reviewing the implementation and practising small changes so I can explain and modify the code myself during a technical discussion.

## 4. Which part of the code do I understand least?

I understand the purpose of the dataset and how machine readings are stored in the SQLite database better than the rest of the application.

I need more practice with the diagnosis function, Flask request and response handling, and how JavaScript calls the backend API and displays the returned data. These are the areas I am focusing on in my preparation for the technical discussion and live coding task.
