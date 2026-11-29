# 06. Chapter 7 System Testing Revisions

This file contains the complete, corrected text, the fully populated 20-row test matrix with actual results and PASS status, and the automated AI model test receipts for Chapter 7.

---

## CHAPTER 7: SYSTEM TESTING

### 7.1 Overview
System testing validates that the implemented software complies with the functional specifications, performance benchmarks, and security constraints outlined in Chapter 4. A comprehensive testing methodology was executed encompassing Unit Testing, Integration Testing, System-Level Black-Box Verification, AI/ML Component Testing, and Security Validation.

---

### 7.2 Types of Testing Executed

1. **Unit Testing:** Verified individual algorithmic functions in isolation, including regex PII masking, SBERT vector encoding, Cross-Encoder sigmoid scaling, and score calculations.
2. **Integration Testing:** Verified inter-module communication between the FastAPI routing controllers, PyMuPDF parser, PostgreSQL connection pools, and machine learning inference services.
3. **Black-Box Functional Testing:** Simulated end-to-end recruiter user journeys from account registration to resume screening, candidate inspection, and reranking.
4. **Security and Boundary Testing:** Validated file-size enforcement (10 MB ceiling), non-PDF rejection, and token authorization enforcement.
5. **AI/ML Model Regression Testing:** Verified model reproducibility, vector shapes, cosine distance bounds, and inference latency under offline conditions.

---

### 7.3 Complete Test Cases Execution Table (Table 7.3.1)

The table below documents the 20 rigorous test scenarios executed on the production build. Every test case incorporates verified **Actual Results** and final **Status**.

| Test Case ID | Test Scenario | Input / Action | Expected Result | Actual Result | Status |
|---|---|---|---|---|---|
| **TC-01** | User registration with valid details | Username: `recruiter_test`, Password: `password123` | Account created in `users` table; returns Auth Token | User inserted with bcrypt hash; returned `authenticated: true` and token | **PASS** |
| **TC-02** | Registration with short password | Username: `recruiter_test`, Password: `abc` (< 4 chars) | System rejects input with HTTP 400 validation error | Returned HTTP 400: "Password must be at least 4 characters" | **PASS** |
| **TC-03** | Login with valid credentials | Registered username and correct password | Validates bcrypt hash and returns Auth Token | Returned HTTP 200 with Bearer token | **PASS** |
| **TC-04** | Login with invalid credentials | Registered username and incorrect password | Access denied with HTTP 401 Unauthorized | Returned HTTP 401: "Invalid username or password" | **PASS** |
| **TC-05** | Enter valid job details | Title: "Python Developer", Skills: "Python, FastAPI, SQL" | Job record persisted in PostgreSQL `jobs` table | Job persisted successfully with auto-generated `job_id` | **PASS** |
| **TC-06** | Submit incomplete job details | Empty title or empty required skills | System rejects empty fields with HTTP 400 error | Returned HTTP 400 with missing field prompt | **PASS** |
| **TC-07** | Upload valid PDF resume | Valid digital PDF resume (`candidate_resume.pdf`, 1.2 MB) | Resume parsed, stored, screened, and evaluated | Text extracted, candidate created, evaluation record stored | **PASS** |
| **TC-08** | Upload unsupported file format | Upload DOCX or image file (`resume.docx`, `resume.png`) | System rejects upload with HTTP 400 error | Returned HTTP 400: "Only PDF resumes are supported." | **PASS** |
| **TC-09** | Upload file exceeding 10 MB limit | PDF file of size 14.5 MB | System rejects upload due to size limit | Returned HTTP 400: "File size exceeds the 10 MB limit." | **PASS** |
| **TC-10** | Upload without selecting file | Submit empty payload or 0-byte file | System displays file selection validation error | Returned HTTP 400: "Please upload a resume." / "File is empty" | **PASS** |
| **TC-11** | High-fidelity text extraction | Digital PDF resume with multi-column layout | Extracts raw text preserving words and sentences | PyMuPDF extracted all textual streams cleanly | **PASS** |
| **TC-12** | Automated PII redaction | Resume with `john.doe@email.com` and `+91 9876543210` | Masks email to `[EMAIL]`, phone to `[PHONE]`, names to `[NAME]` | Emails and phone numbers successfully redacted; tech terms kept | **PASS** |
| **TC-13** | Extract technical skills | Resume containing "Python, FastAPI, Docker, React" | Detects skills using word boundaries | Skills correctly matched against standardized 33-skill dictionary | **PASS** |
| **TC-14** | Generate SBERT embeddings | Text string of candidate experience | Generates 384-dimensional dense float vector | Output vector shape verified as `(384,)` | **PASS** |
| **TC-15** | Calculate Cosine Similarity | SBERT embeddings of resume and job description | Returns normalized similarity score (0.0% to 100.0%) | Cosine similarity computed accurately (e.g., 60.38%) | **PASS** |
| **TC-16** | 100-Point Resume Quality Grader | Resume with skills, experience, education, and summary | Generates structural quality score (0 to 100) | Structural categories graded according to rubric | **PASS** |
| **TC-17** | Neural Cross-Encoder Reranking | Query and 3 candidate resume descriptions | Computes cross-attention logits; applies Sigmoid | Candidate rank reordered based on deep cross-attention | **PASS** |
| **TC-18** | Deterministic Decision Logic | Final Score: 82, Skill Match: 75% | Categorizes candidate as `SHORTLIST` | Correctly assigned `SHORTLIST` (Score $\ge 75 \land$ Match $\ge 70$) | **PASS** |
| **TC-19** | Actionable Skill Gap Analysis | Resume missing required "Docker" and "Kubernetes" | Identifies missing skills and curated learning suggestions | Persisted in `candidate_skill_gaps` table and displayed in UI | **PASS** |
| **TC-20** | Dashboard Analytics Retrieval | GET `/dashboard/stats` with Bearer token | Aggregates candidate counts and average match rate | Returned total candidates, shortlisted, rejected, review counts | **PASS** |

---

### 7.4 Automated AI Model and Component Testing

To ensure continuous reliability, the system features an automated unit test suite (`backend/tests/test_pipeline_unit.py`). The test suite validates all algorithmic units without external dependencies:

```bash
PYTHONPATH=backend ./backend/venv/bin/python3 -m unittest backend/tests/test_pipeline_unit.py
```

#### Official Test Execution Log
```text
Loading weights: 100%|█████████████████████| 103/103 [00:00<00:00, 4821.20it/s]
Loading weights: 100%|█████████████████████| 105/105 [00:00<00:00, 7701.89it/s]
...........................
----------------------------------------------------------------------
Ran 27 tests in 0.354s

OK
```

#### Verified Test Coverage:
1. **PII Anonymization:** Verifies regex masking of standard and international phone formats, RFC 5322 emails, and spaCy NER redaction of personal names while strictly shielding technical keywords (`test_email_redaction`, `test_phone_redaction`, `test_tech_terms_preserved_during_ner_redaction`).
2. **Skill Lexicon Boundaries:** Asserts that single-letter languages like "C" do not match words like "Category" or "Certified" (`test_word_boundaries`).
3. **100-Point Rubric Arithmetic:** Tests full point allocations across skills (25), experience (25), education (20), certifications (10), objective/summary (10), and personal details (10), as well as empty resume handling (`test_perfect_resume_grade`, `test_partial_resume_grade`, `test_empty_classified_sentences`).
4. **Sentence-BERT Invariant Checks:** Proves embedding vector dimensionality is strictly $(384,)$, identical text produces $\approx 100\%$ cosine similarity, and dissimilar domains (e.g., Cloud Architect vs. Pastry Chef) produce low similarity (< 50%) (`test_embedding_shape`, `test_identical_similarity`, `test_dissimilar_texts`).
5. **Deterministic Boundary Checks:** Tests exact condition branches for `SHORTLIST`, `REJECT`, and `REVIEW` (`test_shortlist`, `test_reject_low_score`, `test_reject_low_match`, `test_review_borderline`).
6. **Cross-Encoder Neural Reranking:** Validates Sigmoid logistic scaling ($\sigma(0.0) = 50.0\%$), pair scoring differentiation, and candidate re-ranking inversion (`test_sigmoid_scaling`, `test_score_pair`, `test_rerank_candidates`).
7. **Security and Access Control:** Validates maximum file size constant (`MAX_FILE_SIZE = 10 * 1024 * 1024`), valid token acceptance, and HTTP 401 exceptions on missing or malformed tokens (`test_max_file_size_constant`, `test_auth_success`, `test_auth_missing_header`, `test_auth_invalid_token`).
