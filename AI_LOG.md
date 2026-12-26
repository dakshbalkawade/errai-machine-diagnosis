# AI_LOG.md

## AI Usage During Development

I used ChatGPT throughout this assignment as a coding and learning assistant. It helped me understand the dataset and draft substantial parts of the Python diagnosis logic, Flask API, frontend JavaScript, tests and documentation. I ran the project locally and took responsibility for checking the outputs, investigating the data findings and deciding what to keep.

## 1. AI Usage Record

| Step | Tool | What I asked | What I kept or changed | How I checked it |
|---|---|---|---|---|
| Dataset investigation | ChatGPT | Explain the dataset and suggest checks for missing values, duplicate IDs and inconsistent labels. | Used an AI-assisted inspection script, then reviewed the reported counts and UDI examples. | Ran the script against the downloaded UCI CSV. I checked the 10,000-row count, zero missing values, duplicate IDs, 27 label disagreements and 24 rows with multiple failure labels. |
| Storage and project setup | ChatGPT | Explain a simple way to store the readings and serve them through the required application. | Used SQLite for this small local project and the provided import script to create the database. | Ran the import on my computer and checked that all 10,000 readings were stored. I also queried and viewed sample records. |
| Diagnosis logic | ChatGPT | Help translate the documented HDF, PWF, OSF and TWF conditions into Python. | Used separate rule checks for HDF, PWF and OSF. Kept TWF as a possible cause only, and did not infer RNF from sensor readings. | Ran the diagnosis tests, checked threshold cases and independently re-ran the UDI 51 power calculation in CMD. I reviewed the values and units shown in the result. |
| Flask API and webpage | ChatGPT | Help connect stored machine readings and diagnosis results to a simple browser page. | Used AI-assisted drafts for the Flask routes and the HTML, CSS and JavaScript interface. | Started the Flask server locally, opened the page and checked that machine readings, original labels and diagnosis evidence appeared in the browser. |
| Search, filters and explanations | ChatGPT | Help add UDI search, failure-type filters and plain-English explanations. | Added direct UDI lookup (including normal machines), filters for TWF/HDF/PWF/OSF/RNF and explanations alongside the rule evidence. | Ran all 7 API tests, tried the search and filters in the browser, and checked the displayed UDI 51 PWF explanation. |
| Testing and evaluation | ChatGPT | Suggest boundary tests and a way to compare the deterministic rules with the dataset labels. | Used an AI-assisted test and evaluation implementation. Kept TWF and RNF out of deterministic agreement calculations because the available readings do not establish those random events. | Ran 16 diagnosis tests and 7 API tests. Ran the evaluation on all 10,000 rows and inspected the 12 HDF boundary disagreements. |
| Documentation and submission | ChatGPT | Help organise the README, data notes and AI usage record. | Used AI-assisted drafts, then checked the recorded commands, findings, limitations and repository contents. | Reviewed the files, committed the work in stages and pushed the commits to the GitHub repository. |

## 2. Where did AI give me something wrong or misleading, and how did I notice?

An early explanation of the 12 HDF mismatches was too confident about floating-point precision. I inspected the mismatch records and saw that the CSV displays a temperature difference of 8.6 K, while the original HDF label is 1. The documented rule requires a value strictly below 8.6 K. The CSV stores temperatures to one decimal place, so the exact pre-rounded values and original label-generation details are not available. I corrected the investigation note to describe these as boundary disagreements without claiming a definite cause.

I also checked the diagnosis boundaries with automated tests and reviewed the UDI 51 power calculation rather than relying only on the displayed result.

## 3. Which part did I do or decide myself, and why?

My direct work on the assignment included downloading the UCI dataset, setting up and running the project on my Windows computer, creating the local SQLite database by running the import script, checking the imported record count, running the data inspection and evaluation scripts, reviewing the reported inconsistent UDI records, and testing the application in the browser.

I also checked the UDI 51 power calculation in CMD, tried the new search and failure filters, ran both automated test suites, and handled the Git commands to commit and push the project changes. I kept the original dataset unchanged and accepted the documented limits for TWF and RNF rather than forcing unsupported diagnoses.

The implementation code itself was substantially AI-assisted; I am now practising the Python, diagnosis, Flask and JavaScript parts so I can explain and modify them independently.

## 4. Which part of the code do I understand least?

I understand the dataset and the basic purpose of the SQLite database better than the rest of the application. I still need more practice with the diagnosis function, Flask request and response handling, and the JavaScript code that calls the API and updates the page. I am reviewing these parts and practising small changes without AI assistance so I can walk through the code and make a change during the technical call.
