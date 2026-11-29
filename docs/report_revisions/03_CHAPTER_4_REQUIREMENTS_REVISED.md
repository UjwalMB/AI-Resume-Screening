# 03. Chapter 4 System Requirements and Specification Revisions

This file contains the complete, corrected text for Chapter 4.

---

## CHAPTER 4: SYSTEM REQUIREMENTS AND SPECIFICATION

### 4.1 Overview
This chapter specifies the functional, non-functional, hardware, and software requirements governing the AI-Based Resume Screening and Job Matching System. Establishing precise requirements ensures architectural integrity, predictable system performance, and verified alignment between technical design and implementation.

### 4.2 Functional Requirements

#### 4.2.1 User Authentication and Session Management
- **FR-01 (Account Registration):** The system shall allow recruiters to create an account by providing a unique username and a password of at least 4 characters. Passwords must be securely salted and hashed using `bcrypt`.
- **FR-02 (Secure Login):** The system shall authenticate registered recruiters against the PostgreSQL database or an environment-configured administrator fallback (`ADMIN_USERNAME` / `ADMIN_PASSWORD`), issuing an authorization token (`Bearer <token>`) upon successful verification.
- **FR-03 (Protected Routing):** The system shall protect sensitive endpoints (`/candidates`, `/jobs`, `/dashboard/stats`, `/resume/upload`) by rejecting requests lacking a valid `Authorization` header with HTTP 401 Unauthorized.

#### 4.2.2 Job Management
- **FR-04 (Create Job Opening):** The recruiter shall be able to post a job opening specifying a job title, detailed description, and comma-separated technical skills.
- **FR-05 (View Job Listings):** The system shall display all posted jobs, including unique job IDs, required skills, descriptions, and creation timestamps.

#### 4.2.3 Resume Ingestion and Validation
- **FR-06 (PDF Document Support):** The system shall accept digital resumes strictly in Portable Document Format (`.pdf`). File uploads lacking `.pdf` extension or containing non-PDF MIME types shall be rejected with HTTP 400.
- **FR-07 (File Size Limit):** The system shall enforce a strict maximum upload file size of **10 MB** (`MAX_FILE_SIZE = 10 * 1024 * 1024` bytes). Uploads exceeding this threshold or empty files (0 bytes) shall be rejected with an informative error message.
- **FR-08 (Unique File Persistence):** Uploaded resumes shall be saved to the server's filesystem under an isolated `uploads/` directory with an 8-character UUID prefix prepended to the original filename to prevent namespace collisions.

#### 4.2.4 Text Extraction, PII Redaction, and Preprocessing
- **FR-09 (High-Fidelity PDF Text Extraction):** The system shall extract textual content from uploaded PDF documents using **PyMuPDF** (`pymupdf`), preserving word spacing and punctuation.
- **FR-10 (Automated PII Redaction):** The system shall process extracted text using regex pattern matching and **spaCy** Named Entity Recognition (`en_core_web_sm`) to replace candidate email addresses with `[EMAIL]`, telephone numbers with `[PHONE]`, and personal names with `[NAME]`, while systematically protecting technical terms (e.g., Python, Docker, React, FastAPI) from accidental erasure.

#### 4.2.5 Multi-Factor Hybrid Screening and Scoring
- **FR-11 (Technical Skill Extraction):** The system shall identify technical skills present in the resume by matching against a standardized technical skill dictionary, employing regex word boundaries to prevent false substring matches.
- **FR-12 (Normalized Skill Match Calculation):** The system shall normalize both extracted resume skills and target job required skills using synonymous alias dictionaries (e.g., "react.js" $\rightarrow$ "react", "postgres" $\rightarrow$ "postgresql"), computing the exact matched skill percentage.
- **FR-13 (Semantic SBERT Similarity):** The system shall compute dense 384-dimensional vector embeddings for the resume and job description using **Sentence-BERT** (`all-MiniLM-L6-v2`) and calculate Cosine Similarity scaled to 0–100%.
- **FR-14 (100-Point Resume Quality Grader):** The system shall evaluate structural completeness across skills (max 25 pts), experience (max 25 pts), education (max 20 pts), certifications (max 10 pts), summary/objectives (max 10 pts), and contact information (max 10 pts).
- **FR-15 (Auxiliary ML Classification):** The system shall execute TF-IDF feature extraction and Logistic Regression classification (`resume_model.pkl`) to generate an auxiliary model confidence percentage.
- **FR-16 (Deterministic Cohort Decision):** The system shall synthesize the final score using the 40/30/20/10 weighting formula and classify candidates into **SHORTLIST** ($\text{Score} \ge 75 \land \text{Match} \ge 70$), **REJECT** ($\text{Score} < 50 \lor \text{Match} < 40$), or **REVIEW** (borderline).

#### 4.2.6 Two-Stage Cross-Encoder Reranking
- **FR-17 (Neural Cross-Encoder Reranking):** For fine-grained candidate ranking on specific job openings, the system shall provide an asynchronous reranking service utilizing **Cross-Encoder** (`cross-encoder/ms-marco-MiniLM-L-6-v2`). The model shall compute cross-attention over `(job_description, resume_text)` pairs and output normalized sigmoid relevance scores.

#### 4.2.7 ATS Analysis, Skill Gap Diagnostics, and Job Recommendation
- **FR-18 (ATS Hygiene Analysis):** The system shall analyze structural formatting, bullet point density, section headers, and provide actionable ATS optimization recommendations.
- **FR-19 (Skill Gap Generation):** The system shall identify specific missing competencies required by the job and persist tailored upskilling recommendations.
- **FR-20 (Recruiter Job Recommendations):** Upon resume upload, the system shall automatically compare the candidate profile against all active jobs in the database and rank the top matching roles.

---

## 4.3 Non-Functional Requirements & Security

### 4.3.1 Performance and Scalability
- **Low-Latency Inference:** Initial Bi-Encoder (SBERT) vector similarity calculation shall execute in under 150 milliseconds per resume on CPU. Cross-Encoder reranking of top-10 candidate batches shall complete within 1.5 seconds.
- **Asynchronous Throughput:** Built upon FastAPI's asynchronous event loop (`asyncio`), the backend shall support non-blocking concurrent request handling during file I/O and database operations.

### 4.3.2 Security and Data Integrity
- **Password Hashing:** Passwords are never stored in plaintext. The system implements `bcrypt` with automatic salting, resisting rainbow table and brute-force attacks.
- **Token Authorization:** API endpoints require a Bearer authorization token passed via HTTP request headers.
- **Upload Isolation and Size Restriction:** File uploads are strictly restricted to `.pdf` format and capped at 10 MB, preventing denial-of-service (DoS) via resource exhaustion.
- **Relational Integrity:** PostgreSQL enforces database-level referential integrity with cascading deletes (`ON DELETE CASCADE`) on candidate-resume-evaluation relationships.

---

## 4.4 Hardware Requirements

### Table 4.1: Hardware Environment
| Parameter | Minimum Requirement | Recommended Specification |
|---|---|---|
| **Processor (CPU)** | Intel Core i3 / AMD Ryzen 3 (Quad Core) | Intel Core i5 / i7 (6+ Cores) or Apple Silicon (M1/M2/M3) |
| **System Memory (RAM)** | 8 GB DDR4 | 16 GB DDR4 / Unified Memory |
| **Storage (Disk Space)** | 10 GB available SSD storage | 25 GB available NVMe SSD storage |
| **Network Interface** | Standard 10/100 Mbps Ethernet / Wi-Fi | High-speed broadband connection |
| **Architecture** | 64-bit x86_64 or ARM64 | 64-bit x86_64 or ARM64 |

---

## 4.5 Software Requirements

### Table 4.2: Software Environment
| Category | Tool / Framework | Exact Version in Project | Purpose / Role |
|---|---|---|---|
| **Operating System** | macOS / Linux / Windows 10/11 | macOS Sonoma / Darwin ARM64 | Development and host environment |
| **Programming Language** | Python | 3.11 / 3.13 | Core backend and machine learning runtime |
| **Web Runtime (Frontend)** | Node.js / npm | Node v20+ / npm v10+ | Frontend package management and build tooling |
| **Backend Framework** | **FastAPI** | 0.115.0 | High-performance asynchronous REST API framework |
| **ASGI Web Server** | **Uvicorn** | 0.30.0 | ASGI web server implementation for FastAPI |
| **Production WSGI/ASGI** | **Gunicorn** | 22.0.0 | Production process manager for containerized backend |
| **Relational Database** | **PostgreSQL** | 16-alpine (Docker) | Primary persistent data store for users, jobs, candidates |
| **Database Driver** | **psycopg (psycopg3)** | 3.2.1 [binary] | High-performance PostgreSQL database adapter |
| **Frontend Framework** | **React** | 18.3.1 | Single-Page Application (SPA) component framework |
| **Frontend Build Tool** | **Vite** | 5.4.2 | Ultra-fast frontend development server and bundler |
| **Data Visualization** | **Recharts** | 2.12.7 | Declarative SVG charting library for dashboard metrics |
| **Styling Framework** | **Tailwind CSS / Vanilla CSS** | Custom responsive CSS | Modern UI styling, dark/light accents, and animations |
| **PDF Extraction Engine** | **PyMuPDF (fitz)** | 1.24.9 | Digital PDF text parsing and font decoding |
| **NLP Library** | **spaCy** | 3.7.5 (`en_core_web_sm`) | Named Entity Recognition (NER) for PII redaction |
| **Dense Semantic Vectors** | **Sentence-BERT** | sentence-transformers 5.1.0 | Bi-Encoder embedding model (`all-MiniLM-L6-v2`) |
| **Neural Cross-Encoder** | **Cross-Encoder** | sentence-transformers 5.1.0 | Reranking model (`cross-encoder/ms-marco-MiniLM-L-6-v2`)|
| **Machine Learning** | **scikit-learn** | 1.9.0 | TF-IDF vectorization, Logistic Regression, metrics |
| **Scientific Computing** | **NumPy & SciPy** | NumPy 1.26.4 / SciPy 1.14.0 | Numerical operations, vector math, cosine distance |
| **Data Manipulation** | **Pandas** | 2.2.2 | Tabular dataset management and metric serialization |
| **Model Serialization** | **Joblib** | 1.4.2 | Persistent storage of pre-trained models and vectorizers|
| **Password Hashing** | **bcrypt** | 4.2.0 | Cryptographic password hashing and verification |
| **Containerization** | **Docker & Docker Compose**| Docker 26+, Compose v2 | Multi-container orchestration (Backend, DB, Nginx) |
| **Reverse Proxy** | **Nginx** | alpine | Production reverse proxy and static asset server |

> **Critical Note on Framework Consistency:** Legacy references to Flask, NLTK, and MySQL have been completely removed. The system is exclusively implemented with **FastAPI**, **spaCy**, and **PostgreSQL 16**.
