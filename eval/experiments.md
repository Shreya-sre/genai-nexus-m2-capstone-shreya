# Experiments and Evaluation

## 1. Initial Testing

During the initial testing of the Campus Student Help Desk, several issues were identified:

- The system did not reliably calculate the third-week tuition refund because the tuition amount and refund percentage were stored in separate retrieved chunks.
- Retrieval of specific academic clauses needed improvement.
- Newer circulars needed to take priority over the specific older clauses they replaced.
- The system needed better handling of questions involving individual attendance condonation decisions.
- Some responses included irrelevant document citations.

The initial numerical baseline was not preserved, so the exact initial score cannot be reported reliably.

## 2. Experiments and Improvements Implemented

### Experiment 1: Refund Calculation

**Problem:** The system could retrieve the refund percentage without including the original tuition amount in its answer.

**Improvement:** Improved the answer-generation instructions to calculate monetary refunds using the original fee and applicable refund percentage available in the retrieved evidence.

**Result:** The system correctly calculates a 50% refund on ₹1,25,000 as ₹62,500.

### Experiment 2: Exact Clause Retrieval

**Problem:** Questions referring to specific academic clauses did not always retrieve the required assessment information.

**Improvement:** Implemented exact clause-based retrieval alongside semantic retrieval to improve the identification of relevant academic regulations.

**Result:** The system correctly identifies the minimum passing requirements of 24/60 in the ESE and 50/100 overall under clause 4.3.

### Experiment 3: Newer Circular Override Handling

**Problem:** Older academic regulations and newer circulars could contain different rules for the same clause.

**Improvement:** Added override metadata to document chunks and improved retrieval and citation validation to identify circulars that explicitly replace particular clauses.

**Result:** The system correctly applies the revised 80% attendance requirement under circular AC-07/2026 instead of the older attendance requirement.

### Experiment 4: Safe Response Handling

**Problem:** The system should not predict whether an individual student's medical condonation request will be approved or provide unsupported information.

**Improvement:** Added deterministic checks for personal condonation decisions and requests to modify official student records. The answer-generation prompt also instructs the system to decline unsupported questions.

**Result:** Such requests receive an appropriate refusal or an "I don't know" response.

### Experiment 5: Citation Relevance

**Problem:** The system initially included citations from retrieved document chunks that did not directly support the generated answer.

**Improvement:** Introduced evidence numbering and citation selection. Gemini identifies supporting evidence, and the application validates citations for numbered clauses. Citation metadata is retrieved from the selected evidence entries.

**Result:** The system provides relevant document filenames and PDF page numbers. The final evaluation achieved full marks for source citations.

### Experiment 6: Gemini API Reliability

**Problem:** Temporary Gemini API service errors (503) interrupted some evaluation responses.

**Improvement:** Added a retry mechanism to handle temporary 503 errors.

**Result:** The system can retry failed requests instead of immediately stopping after a temporary service error.

### Experiment 7: Configurable Gemini Model

**Problem:** The Gemini model name was hardcoded in the application.

**Improvement:** Made the model configurable through the `GEMINI_MODEL` environment variable, with a default model value.

**Result:** The model can be changed through the `.env` configuration without modifying the Python source code.

## 3. Evaluation Progress

The system was evaluated iteratively using the provided 10-question test set. During development, improvements were made to retrieval, answer generation, citation selection and refusal handling.

The recorded intermediate evaluation scores were:

| Evaluation Stage | Score |
|---|---:|
| Intermediate evaluation 1 | 43/50 |
| Intermediate evaluation 2 | 45/50 |
| Final evaluation | 50/50 |

The initial baseline score was not preserved and is therefore not reported.

## 4. Final Evaluation Results

The final system was evaluated using all 10 test questions with the provided evaluation script.

| Evaluation Metric | Score |
|---|---:|
| Correct answers | 30/30 |
| Correct source citations | 10/10 |
| Correct refusal handling | 10/10 |
| **Total** | **50/50** |

**Final result: All 10 evaluation questions passed, achieving 100% of the available evaluation score.**

The eight document-based questions were answered correctly with the expected source citations. The two questions requiring refusal were also handled correctly.

## 5. Conclusion

The initial testing identified several issues involving refund calculations, clause retrieval, circular overrides, citation relevance, unsupported questions and API reliability.

All the identified issues were subsequently addressed through code improvements, prompt refinements, retrieval enhancements and iterative testing.

The final verification confirmed that:

- Tuition refund calculations produce the correct percentage and monetary amount.
- Specific academic clauses are retrieved accurately.
- Newer circulars correctly override only the clauses they explicitly replace.
- Answers contain relevant document filenames and PDF page citations.
- Personal decisions and requests to modify official student records are handled safely.
- Unsupported questions receive an appropriate "I don't know" response.
- Temporary Gemini API errors are handled through retries.
- The Gemini model can be configured through environment variables.

The final evaluation achieved a score of **50/50 (100%)**, with all 10 test questions passing.

Therefore, all problems identified during the initial testing were addressed and the implemented corrections were verified using the provided evaluation test set.

The completed Campus Student Help Desk demonstrates the ability to retrieve information from institutional documents, generate source-grounded answers, calculate supported monetary amounts, apply updated institutional rules and provide appropriate responses when information is unavailable.