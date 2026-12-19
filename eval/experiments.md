# Experiments and Evaluation

## 1. Initial Testing

During the initial testing of the Campus Student Help Desk, several issues were identified:

- The system did not reliably calculate the third-week tuition refund because the tuition amount and refund percentage were stored in separate retrieved chunks.
- Retrieval of specific academic clauses needed improvement.
- The system needed better handling of questions involving individual attendance condonation decisions.
- Some responses included irrelevant document citations.

The initial numerical baseline was not preserved, so the exact initial score cannot be reported reliably.

## 2. Experiments and Improvements Implemented

### Experiment 1: Refund Calculation

**Problem:** The system could retrieve the refund percentage without retrieving the tuition amount.

**Improvement:** Added logic to independently verify the tuition amount and refund percentage in the retrieved chunks.

**Result:** The system correctly calculates a 50% refund on ₹1,25,000 as ₹62,500.

### Experiment 2: Retrieval Improvement

**Problem:** Questions referring specifically to clause 4.3 were not always retrieving the required assessment information.

**Improvement:** Implemented exact clause-based retrieval along with semantic retrieval to improve the identification of relevant academic regulations.

**Result:** The system correctly identifies the minimum passing requirements of 24/60 in the ESE and 50/100 overall.

### Experiment 3: Safe Response Handling

**Problem:** The system should not predict whether an individual student's medical condonation request will be approved or provide unsupported information.

**Improvement:** Added deterministic checks for personal condonation decisions, requests to modify official student records and unsupported questions.

**Result:** Such requests receive an appropriate refusal or an "I don't know" response.

### Experiment 4: Citation Relevance

**Problem:** The system initially included citations from all retrieved document chunks, including irrelevant documents.

**Improvement:** Introduced evidence numbering and citation selection. Gemini identifies the evidence supporting its answer, and the application validates the selected evidence against the retrieved chunks.

**Result:** Improved citation relevance while preserving the correct source references.

### Experiment 5: Gemini API Reliability

**Problem:** Temporary Gemini API service errors (503) interrupted some evaluation responses.

**Improvement:** Added a retry mechanism to handle temporary 503 errors.

**Result:** The system can retry failed requests instead of immediately returning a fallback response.

### Experiment 6: Configurable Gemini Model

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

The final system was evaluated using all 10 test questions.

| Evaluation Metric | Score |
|---|---:|
| Correct answers | 30/30 |
| Correct source citations | 10/10 |
| Correct refusal handling | 10/10 |
| **Total** | **50/50** |

**Final result: All 10 evaluation questions passed, achieving 100% of the available evaluation score.**

The eight document-based questions were answered correctly with the expected source citations. The two questions requiring refusal were also handled correctly.

## 5. Conclusion

The experiments demonstrate progressive improvements in document retrieval, answer generation, refund calculations, API reliability, configurable model selection, safety handling and citation relevance.

Through iterative testing and debugging, the Campus Student Help Desk achieved a final evaluation score of 50/50.

The results demonstrate that the system can retrieve relevant information from institutional documents, generate source-grounded answers, provide document and page citations, and decline unsupported or decision-dependent questions.