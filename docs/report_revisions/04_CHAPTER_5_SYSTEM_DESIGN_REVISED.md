# 04. Chapter 5 System Design and Architecture Revisions

This file contains the complete, corrected text, database specifications, and diagram definitions for Chapter 5.

---

## CHAPTER 5: SYSTEM DESIGN

### 5.1 Overview
System design bridges the conceptual requirements defined in Chapter 4 with the technical implementation described in Chapter 6. This chapter articulates the multi-tiered system architecture, modular decomposition, unified modeling language (UML) designs, data flow abstractions, and the formal relational database schema.

---

### 5.2 System Architecture
The system employs a modern, decoupled **Three-Tier Microservice Architecture** orchestrated via Docker containers:
1. **Presentation Tier (Frontend):** Developed using React 18 and Vite. It provides a Single-Page Application (SPA) offering dedicated interfaces for user authentication, job creation, resume upload with real-time feedback, analytics dashboards, and detailed candidate diagnostic views.
2. **Application & Inference Tier (Backend):** Built with FastAPI and Python 3.11/3.13. It exposes asynchronous RESTful endpoints, coordinating PDF text extraction (PyMuPDF), PII anonymization (spaCy NER), semantic embedding generation (Sentence-BERT), machine learning classification (scikit-learn), structural resume scoring (Grader), and secondary neural reranking (Cross-Encoder).
3. **Data Persistence Tier (Database):** Hosted on **PostgreSQL 16**. It maintains referential integrity across candidate records, encrypted user credentials, job requirements, evaluation scores, and skill gap diagnostics.

```mermaid
flowchart TD
    subgraph ClientLayer ["Client Layer (Presentation Tier)"]
        UI["React 18 Single-Page Application (Vite / Tailwind / Recharts)"]
    end

    subgraph GatewayLayer ["Reverse Proxy & Web Server"]
        NGINX["Nginx Reverse Proxy (Port 80/443)"]
    end

    subgraph ServiceLayer ["Application & Inference Tier (FastAPI)"]
        API["FastAPI REST Controller (Uvicorn / Gunicorn)"]
        AUTH["Auth Module (bcrypt / Bearer Token)"]
        PARSER["PDF Parser (PyMuPDF / fitz)"]
        PRE["PII Redaction & Text Preprocessor (spaCy NER)"]
        EXTRACT["Skill Extractor & Normalizer (33-Skill Dictionary)"]
        SBERT["Bi-Encoder Semantic Matcher (all-MiniLM-L6-v2)"]
        GRADE["100-Point Resume Quality Grader"]
        ML["ML Classifier (TF-IDF + Logistic Regression)"]
        RERANK["Neural Cross-Encoder Reranker (ms-marco-MiniLM-L-6-v2)"]
        DECIDE["Decision & Scoring Engine (SHORTLIST / REVIEW / REJECT)"]
        ATS["ATS Analyzer & Skill Gap Recommender"]
    end

    subgraph StorageLayer ["Persistence Tier (PostgreSQL 16)"]
        DB[(PostgreSQL 16 Database)]
        FS[("uploads/ (PDF Storage)")]
    end

    UI -->|HTTP / REST JSON| NGINX
    NGINX -->|Reverse Proxy /api| API
    API --> AUTH
    API --> PARSER
    API --> PRE
    API --> EXTRACT
    API --> SBERT
    API --> GRADE
    API --> ML
    API --> RERANK
    API --> DECIDE
    API --> ATS
    PARSER -->|Write File| FS
    API -->|psycopg Connection Pool| DB
```

---

### 5.3 Modular Breakdown

The system is decomposed into six cohesive functional modules:

#### Module 1: Authentication and Session Security
- Handles user registration with `bcrypt` password hashing.
- Authenticates credentials against PostgreSQL or administrative environment fallbacks.
- Protects API routes via `require_authentication` dependency validating `Bearer <token>` headers.

#### Module 2: Document Ingestion and PII Anonymization
- Validates PDF file integrity and enforces the 10 MB size ceiling.
- Saves files under unique UUID-tagged filenames.
- Extracts plain text via PyMuPDF.
- Redacts phone numbers, emails, and names using regex and spaCy NER while shielding technical skill tokens.

#### Module 3: Technical Skill Extraction and Normalization
- Scans original text against a 33-skill technical lexicon with word boundaries.
- Resolves aliases (e.g., `reactjs`, `react.js` $\rightarrow$ `react`; `postgres` $\rightarrow$ `postgresql`).
- Computes normalized set-intersection match percentages against target job requirements.

#### Module 4: Dense Semantic Matching (Sentence-BERT)
- Encodes job descriptions and resumes into dense 384-dimensional contextual vectors using `all-MiniLM-L6-v2`.
- Computes Cosine Similarity between embedding vectors, capturing conceptual alignment beyond keyword overlap.

#### Module 5: Hybrid Evaluation and Decision Engine
- Evaluates document quality using the 100-point structural rubric (Skills, Experience, Education, Certifications, Objective, Personal Info).
- Evaluates domain confidence using TF-IDF + Logistic Regression.
- Synthesizes the weighted Final Score ($0.40 \cdot \text{Skill} + 0.30 \cdot \text{SBERT} + 0.20 \cdot \text{Quality} + 0.10 \cdot \text{ML}$).
- Categorizes candidates deterministically into SHORTLIST, REVIEW, or REJECT cohorts.

#### Module 6: Two-Stage Cross-Encoder Reranker and Diagnostics
- Performs full cross-attention over resume-job text pairs using `cross-encoder/ms-marco-MiniLM-L-6-v2`.
- Normalizes raw logits to 0–100% via Sigmoid scaling to generate refined candidate rankings.
- Generates ATS formatting compliance feedback and identifies actionable candidate skill gaps.

---

### 5.4 Unified Modeling Language (UML) Diagrams

#### 5.4.1 Use Case Diagram
The system models a single primary human actor: the **Recruiter**. (Candidate self-service and external administration are identified as future enhancements).

```mermaid
flowchart LR
    Recruiter((Recruiter))

    subgraph SystemBoundary ["AI Resume Screening & Job Matching System"]
        UC1([Register Account / Login])
        UC2([Create / View Job Postings])
        UC3([Upload Digital PDF Resumes])
        UC4([Trigger Automated PII Redaction])
        UC5([Execute Hybrid Multi-Factor Screening])
        UC6([Perform Neural Cross-Encoder Reranking])
        UC7([View Candidate Skill Gaps & ATS Hygiene])
        UC8([Inspect Dashboard Statistics])
    end

    Recruiter --> UC1
    Recruiter --> UC2
    Recruiter --> UC3
    Recruiter --> UC4
    Recruiter --> UC5
    Recruiter --> UC6
    Recruiter --> UC7
    Recruiter --> UC8
```

#### 5.4.2 Sequence Diagram: Resume Screening and Reranking Flow

```mermaid
sequenceDiagram
    autonumber
    actor Recruiter as Recruiter (Client UI)
    participant API as FastAPI Backend
    participant Parser as PyMuPDF Extractor
    participant PII as spaCy PII Redactor
    participant Scoring as Hybrid Scoring Engine
    participant SBERT as Sentence-BERT Service
    participant CE as Cross-Encoder Reranker
    participant DB as PostgreSQL 16 Database

    Recruiter->>API: POST /resume/upload (PDF file, job_id, Auth Token)
    API->>API: Validate file (.pdf, <= 10 MB, token)
    API->>Parser: extract_text_from_pdf(file_path)
    Parser-->>API: raw_text
    API->>PII: preprocess_text(raw_text)
    PII-->>API: redacted_text (anonymized)
    API->>DB: INSERT INTO candidates & resumes
    API->>Scoring: calculate_job_match(raw_text, required_skills)
    API->>SBERT: get_embedding() & calculate_similarity()
    API->>Scoring: calculate_score() [100-pt Grader]
    API->>Scoring: predict_resume() [TF-IDF ML Classifier]
    API->>Scoring: calculate_final_job_score(40%, 30%, 20%, 10%)
    API->>Scoring: make_decision(score, match_percentage)
    API->>DB: INSERT INTO evaluations (score, match, decision)
    API->>DB: INSERT INTO candidate_skill_gaps
    API-->>Recruiter: HTTP 200 OK (Screening Result, Cohort, Match %, Breakdown)

    opt Recruiter Requests Reranking
        Recruiter->>API: POST /candidates/rerank (job_id, top_k)
        API->>DB: Fetch evaluated candidate resumes for job_id
        DB-->>API: List of candidate resumes
        API->>CE: rerank_candidates(job_query, candidates)
        CE-->>API: Refined candidate list with cross_encoder_score & reranked_rank
        API-->>Recruiter: HTTP 200 OK (Reranked Candidate List)
    end
```

---

### 5.5 Data Flow Diagrams (DFD)

#### 5.5.1 Level 0 DFD (Context Level)

```mermaid
flowchart LR
    R[Recruiter] -->|Login Credentials, Job Requirements, PDF Resumes| S((0.0 AI Resume Screening System))
    S -->|Screening Scores, Cohort Decisions, Skill Gaps, Dashboard Stats| R
    S <-->|Persistent Application & Evaluation Data| DB[(PostgreSQL 16 Database)]
```

#### 5.5.2 Level 1 DFD (Decomposed System Processes)

```mermaid
flowchart TD
    Recruiter[Recruiter] -->|Credentials| P1(1.0 Authentication & Session Management)
    P1 -->|Auth Token| Recruiter
    P1 <-->|Read / Write Users| D1[(users Table)]

    Recruiter -->|Job Title, Description, Skills| P2(2.0 Job Details Management)
    P2 <-->|Store / Retrieve Jobs| D2[(jobs Table)]

    Recruiter -->|PDF Resume Upload| P3(3.0 Document Ingestion & PII Redaction)
    P3 -->|Extracted Text| P4(4.0 Skill Extraction & NLP Processing)
    P3 <-->|Store Candidate Code & Raw/Redacted Text| D3[(candidates & resumes Tables)]

    P4 -->|Candidate Skills| P5(5.0 Hybrid Scoring & Semantic Matching)
    D2 -->|Job Required Skills & Text| P5
    P5 -->|Embeddings| P5_1[SBERT & Cosine Similarity]
    P5 -->|Quality Score| P5_2[100-Point Grader]
    P5 -->|ML Confidence| P5_3[TF-IDF Logistic Regression]

    P5 -->|Screening Score & Decision| P6(6.0 Decision & Reranking Engine)
    P6 -->|Cross-Attention Pairs| P6_1[Neural Cross-Encoder Reranker]
    P6 <-->|Store Evaluations & Skill Gaps| D4[(evaluations & candidate_skill_gaps)]

    P6 -->|Screening Results & Analytics| P7(7.0 Dashboard & Reporting)
    P7 -->|Visual Analytics & Candidate Rankings| Recruiter
```

---

### 5.6 Database Design (PostgreSQL 16 Relational Schema)

The persistent storage tier is implemented in PostgreSQL 16 (`backend/init.sql`). It comprises exactly **six tables** enforcing strong typing, foreign key constraints, and cascading integrity:

#### 1. `users` Table
Stores registered recruiter accounts and encrypted credentials.
| Column | Data Type | Constraints | Description |
|---|---|---|---|
| `id` | `SERIAL` | `PRIMARY KEY` | Unique auto-incrementing user ID |
| `username` | `VARCHAR(100)` | `UNIQUE, NOT NULL` | Recruiter username |
| `password_hash` | `VARCHAR(255)` | `NOT NULL` | `bcrypt`-hashed salted password |
| `created_at` | `TIMESTAMP` | `DEFAULT CURRENT_TIMESTAMP` | Account creation timestamp |

#### 2. `candidates` Table
Maintains anonymized candidate identifiers for privacy-preserving screening.
| Column | Data Type | Constraints | Description |
|---|---|---|---|
| `id` | `SERIAL` | `PRIMARY KEY` | Unique candidate identifier |
| `candidate_code` | `VARCHAR(50)` | `UNIQUE, NOT NULL` | Pseudonymous code (e.g., `CANDIDATE-01`) |
| `created_at` | `TIMESTAMP` | `DEFAULT CURRENT_TIMESTAMP` | Candidate creation timestamp |

#### 3. `resumes` Table
Stores uploaded resume filenames along with raw and PII-redacted text.
| Column | Data Type | Constraints | Description |
|---|---|---|---|
| `id` | `SERIAL` | `PRIMARY KEY` | Unique resume identifier |
| `candidate_id` | `INTEGER` | `REFERENCES candidates(id) ON DELETE CASCADE` | Associated candidate record |
| `filename` | `VARCHAR(255)` | Nullable | Uploaded file name on disk |
| `raw_text` | `TEXT` | Nullable | Unprocessed extracted resume text |
| `redacted_text` | `TEXT` | Nullable | Anonymized text with PII masked |
| `created_at` | `TIMESTAMP` | `DEFAULT CURRENT_TIMESTAMP` | Resume upload timestamp |

#### 4. `jobs` Table
Maintains job opening definitions and skill requirements.
| Column | Data Type | Constraints | Description |
|---|---|---|---|
| `id` | `SERIAL` | `PRIMARY KEY` | Unique job identifier |
| `title` | `VARCHAR(255)` | `NOT NULL` | Job role title (e.g., "Python Developer") |
| `description` | `TEXT` | Nullable | Full position description |
| `required_skills` | `TEXT` | Nullable | Comma-separated list of required technical skills |
| `created_at` | `TIMESTAMP` | `DEFAULT CURRENT_TIMESTAMP` | Job creation timestamp |

#### 5. `evaluations` Table
Stores multi-factor screening results and decision outcomes.
| Column | Data Type | Constraints | Description |
|---|---|---|---|
| `id` | `SERIAL` | `PRIMARY KEY` | Unique evaluation record ID |
| `resume_id` | `INTEGER` | `REFERENCES resumes(id) ON DELETE CASCADE` | Evaluated resume reference |
| `job_id` | `INTEGER` | `REFERENCES jobs(id) ON DELETE SET NULL` | Target job opening reference |
| `score` | `INTEGER` | Nullable | Weighted final score (0–100) |
| `match_percentage`| `DECIMAL(5, 2)`| Nullable | Normalized skill match percentage (0–100%) |
| `summary` | `TEXT` | Nullable | Structural summary generated by Grader |
| `decision` | `VARCHAR(20)` | Nullable | Cohort: `SHORTLIST`, `REVIEW`, or `REJECT` |
| `ml_prediction` | `VARCHAR(20)` | Nullable | Machine learning domain prediction |
| `ml_confidence` | `DECIMAL(5, 2)`| Nullable | Machine learning classification confidence (%) |
| `created_at` | `TIMESTAMP` | `DEFAULT CURRENT_TIMESTAMP` | Evaluation completion timestamp |

#### 6. `candidate_skill_gaps` Table
Maintains detailed skill gap diagnostics and upskilling recommendations.
| Column | Data Type | Constraints | Description |
|---|---|---|---|
| `id` | `SERIAL` | `PRIMARY KEY` | Unique diagnostic record ID |
| `candidate_id` | `INTEGER` | `REFERENCES candidates(id) ON DELETE CASCADE` | Candidate reference |
| `matched_skills` | `TEXT` | Nullable | JSON/comma-separated matched skills |
| `missing_skills` | `TEXT` | Nullable | JSON/comma-separated missing skills |
| `recommendations` | `TEXT` | Nullable | JSON-serialized upskilling courses & suggestions |
| `created_at` | `TIMESTAMP` | `DEFAULT CURRENT_TIMESTAMP` | Analysis timestamp |

---

### 5.7 Entity-Relationship (ER) Diagram

```mermaid
erDiagram
    users {
        int id PK
        varchar username UK
        varchar password_hash
        timestamp created_at
    }

    candidates {
        int id PK
        varchar candidate_code UK
        timestamp created_at
    }

    resumes {
        int id PK
        int candidate_id FK
        varchar filename
        text raw_text
        text redacted_text
        timestamp created_at
    }

    jobs {
        int id PK
        varchar title
        text description
        text required_skills
        timestamp created_at
    }

    evaluations {
        int id PK
        int resume_id FK
        int job_id FK
        int score
        decimal match_percentage
        text summary
        varchar decision
        varchar ml_prediction
        decimal ml_confidence
        timestamp created_at
    }

    candidate_skill_gaps {
        int id PK
        int candidate_id FK
        text matched_skills
        text missing_skills
        text recommendations
        timestamp created_at
    }

    candidates ||--o{ resumes : "has"
    candidates ||--o{ candidate_skill_gaps : "diagnosed_with"
    resumes ||--o{ evaluations : "evaluated_in"
    jobs ||--o{ evaluations : "targets"
```
