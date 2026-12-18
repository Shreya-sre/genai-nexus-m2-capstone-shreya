# Experiments and Evaluation

## 1. Initial Testing

During the initial testing of the Campus Student Help Desk, several issues were identified:

- The system did not reliably calculate the third-week tuition refund because the tuition amount and refund percentage were stored in separate retrieved chunks.
- Retrieval of specific academic clauses needed improvement.
- The system needed better handling of questions involving individual attendance condonation decisions.
- Some responses included irrelevant document citations.

The exact numerical baseline score was not preserved.

## 2. Improvements Implemented

### Experiment 1: Refund Calculation

**Problem:** The system could retrieve the refund percentage without retrieving the tuition amount.

**Improvement:** Added logic to independently verify the tuition amount and refund percentage in the retrieved chunks.

**Result:** The system correctly calculates a 50% refund on ₹1,25,000 as ₹62,500.

### Experiment 2: Retrieval Improvement

**Problem:** Questions referring specifically to clause 4.3 were not always retrieving the required assessment information.

**Improvement:** Added an alternative semantic retrieval query and a direct evidence check.

**Result:** The system correctly identifies the minimum passing requirements of 24/60 in the ESE and 50/100 overall.

### Experiment 3: Safe Response Handling

**Problem:** The system should not predict whether an individual student's medical condonation request will be approved.

**Improvement:** Added deterministic checks for personal condonation decisions and requests to modify official student records.

**Result:** Unsupported or inappropriate requests receive an "I don't know" response or an appropriate refusal.

### Experiment 4: Citation Relevance

**Problem:** The system initially included citations from all retrieved document chunks, including irrelevant documents.

**Improvement:** Introduced evidence numbering and citation selection. Gemini identifies the evidence supporting its answer, and the application validates the selected evidence against the retrieved chunks.

**Result:** Irrelevant citations were reduced while preserving the correct source references.

## 3. Final Evaluation Results

The final system was evaluated using 10 test questions.

| Evaluation Metric | Score |
|---|---:|
| Correct answers | 30/30 |
| Correct source citations | 10/10 |
| Correct refusal handling | 10/10 |
| **Total** | **50/50** |

All 10 evaluation questions passed.

## 4. Conclusion

The experiments demonstrate progressive improvements in document retrieval, answer generation, refund calculations, safety handling and citation relevance.

The final evaluation achieved 50/50, demonstrating that the system successfully answered the supported questions, cited the expected sources and declined unsupported questions.