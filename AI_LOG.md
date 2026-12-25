

\# AI\_LOG.md



\## AI Usage During Development



I used ChatGPT during this assignment as a coding assistant and

for understanding technical concepts. I did not treat its

suggestions as automatically correct. I ran the code, checked

the outputs and reviewed unexpected results before accepting

implementation decisions.



\## 1. AI Usage Record



| Step | Tool | What I asked | What I kept or changed | How I checked it |

|---|---|---|---|---|

| Dataset Investigation | ChatGPT | Help me understand the dataset structure and identify useful checks. | Used a Python script to inspect columns, missing values, duplicate IDs and failure labels. | Ran it on the original CSV and reviewed the actual counts and suspicious UDI records. |

| Data Analysis | ChatGPT | Explain how to interpret multiple failure labels and disagreements. | Kept the original records unchanged and documented the inconsistencies separately. | Checked the 27 disagreements and 24 records with multiple failure labels in the output. |

| Diagnosis Logic | ChatGPT | Help translate documented engineering conditions into Python rules. | Implemented separate checks for HDF, PWF and OSF. Kept TWF as a possible cause because sensor readings alone cannot confirm the random trigger. | Checked the calculations manually using sample readings and tested the individual conditions. |

| Database and API | ChatGPT | Explain how to store readings and expose them through Flask. | Used SQLite for storage and Flask for retrieving machine records and their diagnoses. | Confirmed that 10,000 records were imported and tested successful, invalid and missing-ID requests. |

| Frontend | ChatGPT | Help connect the diagnosis results to a simple browser interface. | Used HTML, CSS and JavaScript to display readings, original labels and supporting evidence. | Opened the application locally and selected different machines to check the displayed results. |

| Testing | ChatGPT | Suggest tests for normal readings, failure conditions and threshold boundaries. | Added automated tests for HDF, PWF, OSF and invalid inputs. | Executed the tests and verified that all 16 test methods passed. |

| Evaluation | ChatGPT | Help compare the diagnosis output with the original dataset labels. | Used separate evaluation and mismatch-investigation scripts. Kept TWF and RNF out of the deterministic comparison. | Evaluated all 10,000 records and inspected the 12 HDF mismatch records individually. |



\## 2. Where did AI give something wrong or misleading, and how did I notice?



One explanation about the HDF mismatches initially focused

too confidently on floating-point precision.



I investigated the 12 records separately and found that their

displayed temperature difference was exactly 8.6 K, while

their original HDF label was 1.



The documented rule specifies a temperature difference below

8.6 K. I therefore kept the strict boundary condition instead

of changing the threshold just to increase the match count.



The exact reason for the original label differences cannot

be confirmed from the available CSV values.



This investigation also helped me understand why boundary

conditions and the precision of sensor values matter in

engineering calculations.



I checked the other important conditions using manual

calculations and automated tests rather than relying only

on the suggested code.



\## 3. Which part did I write or decide without AI, and why?



I handled the local project setup, dataset download, execution

of scripts, database verification and application testing.



I also reviewed the actual investigation results and kept

the original dataset unchanged.



A few important implementation decisions were:



\- Using SQLite because the project is small and does not

&#x20; require a separate database server.

\- Keeping the diagnosis rule-based rather than introducing

&#x20; an unnecessary trained model.

\- Showing supporting evidence instead of displaying only

&#x20; a failure name.

\- Reporting uncertain outcomes rather than forcing a

&#x20; diagnosis when the available readings are insufficient.

\- Keeping the documented HDF threshold unchanged even

&#x20; though 12 dataset records did not match.



I used AI assistance for implementation, but checked the

outputs and reviewed the decisions before accepting them.



\## 4. Which part of the code do I understand least?



I am comfortable with the overall data flow, SQL queries,

basic Python conditions and the failure calculations.



I still need more practice with floating-point precision,

how Flask handles requests and responses, and how the

frontend communicates with backend APIs.



I plan to improve these areas by reviewing the relevant

functions and practising small modifications without AI.



