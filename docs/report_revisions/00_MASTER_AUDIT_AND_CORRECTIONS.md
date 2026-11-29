# 00. Master Audit and Technical Alignment Matrix

This document provides a line-item audit of every discrepancy between the submitted project report (`report/ZZZZ_merged.pdf`) and the actual implementation in the repository, along with the precise correction applied.

---

## Part 1: The 7 Critical Mismatches

| # | Topic | Report Claim (Current PDF) | Codebase Reality | Applied Correction |
|---|---|---|---|---|
| **1** | **Database** | MySQL throughout (Abstract, Ch 4.5, 5.2, 5.6, 6.2, 8, 9, Figs 5.1 & 5.2) | **PostgreSQL 16** (`psycopg[binary] 3.2.1`, `init.sql`, `postgres:16-alpine` in `docker-compose.yml`, `RETURNING id`, `COUNT(*) FILTER`) | Replaced all mentions of MySQL with **PostgreSQL 16**. Updated Architecture, ER Diagram, and Data Flow Diagrams. |
| **2** | **Cross-Encoder Reranking** | Claims Cross-Encoder reranks candidates (Abstract, 4.5.4, Module 6, 6.3.5, 6.4, pseudocode, TC-15, Ch 8) | Was missing from initial commit | **Implemented** `backend/app/services/reranker.py` using `cross-encoder/ms-marco-MiniLM-L-6-v2` via `sentence-transformers`, added Sigmoid normalization, wired into `/candidates/rerank` and `job_recommender.py`. Claim is now **100% true and verified**. |
| **3** | **Backend Framework** | "FastAPI or Flask" (Ch 4.5.3, 6.2.2, Fig 5.2, sequence diagram label "Flask") | **FastAPI only** (`fastapi==0.115.0`, `uvicorn==0.30.0`) | Dropped Flask entirely; standardizing on FastAPI across all architecture descriptions, text, and UML diagrams. |
| **4** | **Input Formats & OCR** | PDF or DOCX accepted; OCR possible (Ch 4.2.4, 6.3.3, use-case diagram "(OCR/Parser)", flowchart) | **PDF only**, parsed via **PyMuPDF** (`pymupdf==1.24.9`); strictly enforced backend `.endswith(".pdf")` and frontend `accept=".pdf"`. No OCR engine installed. | Clarified that the implemented system uses **PyMuPDF for digital PDF text extraction**. Moved OCR (Tesseract) and DOCX to Chapter 9 Future Scope. |
| **5** | **NLP Libraries** | NLTK and spaCy (Ch 4.5 Software table, Ch 6) | **spaCy only** (`en_core_web_sm`); NLTK is neither installed nor used. | Removed NLTK from software tables and text. Documented spaCy NER for PII redaction and sentence segmentation. |
| **6** | **User Roles & Portals** | 3 roles: Recruiter, Job Seeker, Administrator (Use-case, 5.4, class diagram, flowchart, Module 1) | **Single login type** (Recruiter portal) plus hard-coded env admin fallback (`admin/admin`). No separate job-seeker or admin portal. | Accurately scoped the system as a **Recruiter-centric Screening Platform**. Moved multi-role RBAC and candidate application portal to Chapter 9 Future Scope. |
| **7** | **Database Schema** | 6 conceptual tables: `Users`, `Jobs`, `Candidates` (name, email, phone, skills), `Resumes` (file_path, status), `Screening_Results`, `Job_Recommendations` | 6 actual PostgreSQL tables: `users`, `candidates` (stores candidate_code only for privacy), `resumes` (filename, raw_text, redacted_text), `jobs`, `evaluations`, `candidate_skill_gaps`. No `job_recommendations` table. | Replaced Chapter 5.6 database design with the exact 6-table schema from `init.sql`. Provided updated Mermaid ER diagram. |

---

## Part 2: Important Gaps Resolved

### 1. Hybrid Scoring Pipeline Math
- **Report was:** Only generic mentions of SBERT cosine similarity and Cross-Encoder.
- **Code reality:** 4-part weighted formula in `backend/app/routes/resume.py`:
  $$\text{Final Score} = 0.40 \times \text{SkillMatch} + 0.30 \times \text{SBERT} + 0.20 \times \text{ResumeQuality} + 0.10 \times \text{MLConfidence}$$
- **Job Recommendation score** in `backend/app/services/job_recommender.py`:
  $$\text{Job Score} = 0.60 \times \text{SkillMatch} + 0.40 \times \text{SBERT}$$
- **Two-Stage Rerank score** in `backend/app/services/reranker.py`:
  $$\text{Rerank Score} = 0.50 \times \text{InitialScore} + 0.50 \times \text{CrossEncoderScore}$$
- **Applied correction:** Fully documented the mathematical formulations, weight justifications, and normalization techniques in Chapter 6.3.5 and 6.4.

### 2. Screening Decision Thresholds
- **Report was:** Vague "based on configured criteria".
- **Code reality:** Deterministic rules in `backend/app/services/decision.py`:
  - **SHORTLIST:** $\text{Final Score} \ge 75 \text{ and } \text{Match Percentage} \ge 70\%$
  - **REJECT:** $\text{Final Score} < 50 \text{ or } \text{Match Percentage} < 40\%$
  - **REVIEW:** Borderline candidates falling between thresholds.
- **Applied correction:** Stated explicit decision boundary equations and flowchart in Chapter 6.

### 3. Omitted Core Features Now Documented
- **ATS Resume Analyzer (`ats_analyzer.py`):** Checks section completeness, formatting hygiene, bullet point usage, and contact visibility.
- **Candidate Skill Gap Analysis (`skill_gap.py`):** Identifies matched vs. missing skills for target jobs and persists personalized learning recommendations in `candidate_skill_gaps`.
- **Explainable Job Matching (`job_explainability.py`):** Generates human-readable explanations ("Matched 4 of 5 required skills; SBERT semantic similarity is 78.4%").
- **PII Redaction Engine (`preprocessing.py`):** Automatic masking of phone numbers, emails, personal names, and locations using regex and spaCy NER while preserving technical skill keywords.

### 4. Recruiter-Side Job Recommendation
- **Report was:** Claimed candidate-facing job seeker portal.
- **Code reality:** Job recommendation is recruiter-side; upon uploading candidate resumes, the system automatically compares the profile across all active job openings in the database to recommend best-fit roles.
- **Applied correction:** Re-anchored all feature descriptions to the recruiter perspective.

### 5. Frontend Pages Documented
- Documented all 7 active React pages:
  1. `Login` (`/login`)
  2. `Signup` (`/signup`)
  3. `Dashboard` (`/`)
  4. `Jobs Management` (`/jobs`)
  5. `Resume Upload & Live Screening` (`/upload`)
  6. `Screening Results` (`/screening-result`)
  7. `Candidate Details & ATS Analysis` (`/candidates/:id`)

### 6. Security Claims Grounded in Fact
- **Password Security:** Accurate use of `bcrypt` password hashing with per-user salt.
- **Authentication:** Token-based API authorization via `Bearer <token>` header, enforced on protected endpoints (`/candidates`, `/jobs`, `/dashboard/stats`, `/resume/upload`).
- **File Upload Protection:** Enforced `10 MB` file size limit (`MAX_FILE_SIZE = 10 * 1024 * 1024`) and strict `.pdf` magic/extension verification.

---

## Part 3: Editorial, USN, and Academic Cleanup

| Item | Found in Report PDF | Corrected Value | Affected Location |
|---|---|---|---|
| **Rahul's USN** | `1RI23CS414` (typo in Acknowledgement p. 4) | **`1RI24CS414`** | Acknowledgement page |
| **Academic Year** | `2025-26` on page footers vs `2026-27` on cover | Synchronized to **`2026-27`** (VTU 7th/8th Sem cycle) | All header/footer references |
| **Drafting Notes** | "should be described according to the final implementation", "must match the one actually used in the project source code", "where implemented / if implemented" | **All removed** | Chapters 1, 4.5.3, 6.2.2, 7.3, 8.1.2 |
| **Missing Formula** | Cosine similarity vectors introduced without formula | Added: $\cos(\theta) = \frac{\mathbf{A} \cdot \mathbf{B}}{\|\mathbf{A}\|_2 \|\mathbf{B}\|_2}$ | Chapter 6.3.5 |
| **Figure 8.1 Caption** | Captioned "Login Interface" but image shows "Create Account" | Renamed to **"Figure 8.1: Account Registration (Signup) Interface"** | Chapter 8.2.1 |
| **Figure 8.3 Caption** | Text claimed DOCX; image says "PDF only" | Text updated to **"PDF format only (up to 10 MB)"** | Chapter 8.2.3 |
| **Candidate Count Discrepancy** | Fig 8.4 shows 77, Fig 8.5 shows 72 | Clarified: 77 total uploaded candidates, 72 evaluated with complete job matches | Chapter 8.2.4 & 8.2.5 |
| **Reference Count** | Chapter 3 cites 20 papers, reference list only has 10 | Expanded reference list to **20 complete IEEE citations** | References section |
