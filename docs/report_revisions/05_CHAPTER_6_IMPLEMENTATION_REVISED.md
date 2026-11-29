# 05. Chapter 6 System Implementation and Scoring Methodology Revisions

This file contains the complete, corrected text and mathematical formulations for Chapter 6.

---

## CHAPTER 6: SYSTEM IMPLEMENTATION

### 6.1 Overview
This chapter details the technical implementation of the AI-Based Resume Screening and Job Matching System. It documents the document ingestion pipeline, PII anonymization, multi-factor hybrid scoring formulation, neural Cross-Encoder reranking, ATS diagnostics, and user interface workflows.

---

### 6.2 Implementation Environment and Libraries
The backend is implemented in Python 3.11/3.13 utilizing **FastAPI** (`0.115.0`) as the high-concurrency web API framework. The primary software components include:
- **PyMuPDF (`pymupdf==1.24.9`):** Fast C-backed PDF parsing and text stream decoding.
- **spaCy (`spacy==3.7.5`):** Industrial-grade NLP pipeline utilizing the `en_core_web_sm` model for Named Entity Recognition.
- **Sentence-Transformers (`5.1.0`):** Provides PyTorch implementations for Bi-Encoder embedding generation (`all-MiniLM-L6-v2`) and neural Cross-Encoder reranking (`cross-encoder/ms-marco-MiniLM-L-6-v2`).
- **scikit-learn (`1.9.0`):** TF-IDF feature extraction, Logistic Regression modeling, and Cosine Distance metrics.
- **psycopg (`3.2.1`):** Native PostgreSQL binary database adapter.
- **bcrypt (`4.2.0`):** Cryptographic password hashing.

---

### 6.3 Module-Wise Technical Implementation

#### 6.3.1 Document Ingestion and PDF Parsing (`parser.py`)
PDF documents are parsed using PyMuPDF (`fitz`), which traverses document page trees to extract raw UTF-8 text streams:
```python
import pymupdf

def extract_text_from_pdf(file_path: str) -> str:
    """Extract clean textual stream from digital PDF resume."""
    document = pymupdf.open(file_path)
    full_text = []
    for page in document:
        full_text.append(page.get_text("text"))
    return "\n".join(full_text)
```

#### 6.3.2 Privacy-Preserving PII Redaction Engine (`preprocessing.py`)
To prevent demographic bias, the system anonymizes resumes prior to recruiter review:
1. **Email Redaction:** Matches standard RFC 5322 regex patterns and substitutes with `[EMAIL]`.
2. **Phone Redaction:** Detects 10-digit international and domestic phone numbers (`+91` / standard mobile) and substitutes with `[PHONE]`.
3. **Technical Skill Protection:** Shields 33 critical technical keywords (e.g., Python, Docker, React, PostgreSQL) by temporarily swapping them with unambiguous placeholders (`__TECH_i__`) so that subsequent NLP models do not misclassify technologies as geographic locations or personal names.
4. **spaCy Named Entity Recognition:** Ingests the protected text into `en_core_web_sm` to identify entities tagged as `PERSON`, `GPE`, or `LOC`, substituting them with `[NAME]` and `[LOCATION]`.
5. **Placeholder Reconstitution:** Restores original technical keywords from the placeholder map.

#### 6.3.3 Technical Skill Extraction and Normalization (`skill_extractor.py`, `job_match.py`)
Technical skills are extracted using regular expressions enforced with negative lookbehind and lookahead word boundaries (`(?<!\w)skill(?!\w)`). This prevents erroneous partial matches (e.g., preventing the single-letter language "C" from falsely matching the word "Certified" or "Category").

Extracted skills and job requirements are normalized against a canonical alias lexicon:
$$\text{Normalize}(s) = \begin{cases} 
\text{"react"} & \text{if } s \in \{\text{"reactjs"}, \text{"react.js"}, \text{"react js"}\} \\
\text{"javascript"} & \text{if } s \in \{\text{"js"}, \text{"java script"}\} \\
\text{"fastapi"} & \text{if } s \in \{\text{"fast api"}, \text{"fast-api"}\} \\
\text{"postgresql"} & \text{if } s \in \{\text{"postgres"}, \text{"postgre"}\} \\
\text{"node.js"} & \text{if } s \in \{\text{"nodejs"}, \text{"node js"}\} \\
s & \text{otherwise}
\end{cases}$$

The normalized **Skill Match Percentage** is defined as:
$$\text{SkillMatch} = \left( \frac{|\mathcal{S}_{\text{resume}} \cap \mathcal{S}_{\text{job}}|}{|\mathcal{S}_{\text{job}}|} \right) \times 100\%$$
where $\mathcal{S}_{\text{resume}}$ is the set of normalized candidate skills and $\mathcal{S}_{\text{job}}$ is the set of required job skills.

---

### 6.4 Mathematical Methodology & Scoring Formulation

#### 6.4.1 Semantic Vector Similarity via Sentence-BERT (`sbert_service.py`)
The system employs Sentence-BERT (`all-MiniLM-L6-v2`), a 6-layer MiniLM transformer fine-tuned on over 1 billion sentence pairs. SBERT maps arbitrary-length textual descriptions into a fixed 384-dimensional dense vector space $\mathbb{R}^{384}$.

Let $\mathbf{A} \in \mathbb{R}^{384}$ be the embedding vector of the resume text and $\mathbf{B} \in \mathbb{R}^{384}$ be the embedding vector of the composite job posting (title, description, and required skills). The **Cosine Similarity** is mathematically formulated as:
$$\text{Cosine Similarity}(\mathbf{A}, \mathbf{B}) = \frac{\mathbf{A} \cdot \mathbf{B}}{\|\mathbf{A}\|_2 \|\mathbf{B}\|_2} = \frac{\sum_{i=1}^{384} A_i B_i}{\sqrt{\sum_{i=1}^{384} A_i^2} \sqrt{\sum_{i=1}^{384} B_i^2}}$$

The metric is scaled to a percentage score:
$$\text{SBERT}_{\text{score}} = \max\left(0, \min\left(100, \text{Cosine Similarity}(\mathbf{A}, \mathbf{B}) \times 100\right)\right)$$

#### 6.4.2 100-Point Structural Resume Quality Grader (`grader.py`)
The structural resume quality score independently evaluates the document's professional completeness across six weighted categories (Total = 100 points):
| Category | Evaluated Criteria | Maximum Points | Point Allocation Rules |
|---|---|---|---|
| **Skills** | Technical and domain skill items | **25 pts** | $\ge 3$ items: 25 pts; 2 items: 20 pts; 1 item: 12 pts |
| **Experience / Projects** | Professional employment or project descriptions | **25 pts** | $\ge 3$ items: 25 pts; 2 items: 20 pts; 1 item: 12 pts |
| **Education** | Academic degrees and collegiate credentials | **20 pts** | $\ge 2$ items: 20 pts; 1 item: 15 pts |
| **Certifications** | Professional licenses or accredited courses | **10 pts** | $\ge 2$ items: 10 pts; 1 item: 7 pts |
| **Objectives & Summary** | Career objective or executive professional summary | **10 pts** | Objective present: 5 pts; Summary present: 5 pts |
| **Personal & Contact Info** | Contact details and biographical indicators | **10 pts** | Present: 10 pts; Absent: 0 pts |
| **Total Quality Score** | $\sum \text{Category Points}$ | **100 pts** | Capped at $\min(\text{score}, 100)$ |

#### 6.4.3 Auxiliary Machine Learning Classification (`ml/`)
Resumes are vectorized using Term Frequency-Inverse Document Frequency (TF-IDF) with unigram tokens, stop-word removal, and maximum vocabulary size of 5,000 features:
$$\text{TF-IDF}(t, d, D) = \text{TF}(t, d) \times \log\left(\frac{1 + |D|}{1 + |\{d \in D : t \in d\}|}\right) + 1$$
A multinomial **Logistic Regression** classifier computes class probabilities:
$$P(y = k \mid \mathbf{x}) = \frac{e^{\mathbf{w}_k^T \mathbf{x} + b_k}}{\sum_{j=1}^K e^{\mathbf{w}_j^T \mathbf{x} + b_j}}$$
The ML confidence score is defined as:
$$\text{ML}_{\text{confidence}} = \max_k P(y = k \mid \mathbf{x}) \times 100\%$$

#### 6.4.4 Composite Hybrid Final Score (`resume.py`)
The primary screening score integrates all four objective dimensions:
$$\text{Final Score} = 0.40 \times \text{SkillMatch} + 0.30 \times \text{SBERT}_{\text{score}} + 0.20 \times \text{ResumeQuality} + 0.10 \times \text{ML}_{\text{confidence}}$$

#### 6.4.5 Recruiter Job Recommendation Score (`job_recommender.py`)
When matching a candidate against available vacancies in the database:
$$\text{Job Score} = 0.60 \times \text{SkillMatch} + 0.40 \times \text{SBERT}_{\text{score}}$$

#### 6.4.6 Deterministic Decision Rules (`decision.py`)
Candidates are partitioned into three transparent hiring cohorts:
$$\text{Decision}(\text{Final Score}, \text{SkillMatch}) = \begin{cases}
\textbf{SHORTLIST} & \text{if } \text{Final Score} \ge 75 \text{ and } \text{SkillMatch} \ge 70\% \\
\textbf{REJECT} & \text{if } \text{Final Score} < 50 \text{ or } \text{SkillMatch} < 40\% \\
\textbf{REVIEW} & \text{otherwise (borderline candidates)}
\end{cases}$$

---

### 6.5 Two-Stage Neural Cross-Encoder Reranking (`reranker.py`)

While Bi-Encoder models (such as SBERT) enable rapid retrieval by computing separate embeddings for resumes and jobs, they compress entire documents into a single fixed vector, potentially overlooking subtle qualification dependencies. To provide state-of-the-art ranking accuracy, the system integrates a **Two-Stage Retrieval and Reranking Pipeline**:

```
Stage 1 (Bi-Encoder Retrieval):
Resume Text  ──> [ SBERT ] ──> Embedding A ─┐
Job Posting  ──> [ SBERT ] ──> Embedding B ─┴─> Cosine Sim ──> Top Candidates

Stage 2 (Cross-Attention Reranking):
(Job Query, Resume Text) ──> [ Neural Cross-Encoder ] ──> Cross-Attention ──> Sigmoid ──> Rerank Score
```

In Stage 2, candidate resumes are paired directly with the job description and fed into `cross-encoder/ms-marco-MiniLM-L-6-v2`. The model evaluates cross-token attention across all layers. The raw logit output $z \in \mathbb{R}$ is normalized via the standard logistic sigmoid function:
$$\sigma(z) = \frac{1}{1 + e^{-z}} \times 100\%$$

The **Final Rerank Score** blends the Cross-Encoder score with the Stage 1 score:
$$\text{Rerank Score} = 0.50 \times \text{InitialScore} + 0.50 \times \sigma(z)$$
Candidates are subsequently sorted descending by $\text{Rerank Score}$ to establish the refined `reranked_rank`.

---

### 6.6 User Interface & Frontend Implementation

The frontend is implemented as a Single-Page Application (SPA) structured across seven core views:
1. **Signup Page (`/signup`):** Allows recruiter registration with client-side credential length validation.
2. **Login Page (`/login`):** Validates credentials, saves the Bearer authentication token in browser `localStorage`, and configures global Axios interceptors.
3. **Dashboard (`/`):** Displays aggregated recruitment metrics using Recharts (Total Candidates, Shortlisted, Rejected, Under Review, and Average Match Rate).
4. **Job Management Page (`/jobs`):** Allows creation and review of active job openings and required skill definitions.
5. **Resume Upload Page (`/upload`):** Drag-and-drop PDF dropzone enforcing the 10 MB limit and providing live screening progress feedback.
6. **Screening Result Page (`/screening-result`):** Real-time candidate evaluation summary with visual score gauges, decision badge, and job recommendations.
7. **Candidate Details Page (`/candidates/:id`):** Deep diagnostic view displaying extracted skills, ATS hygiene analysis, and personalized skill gap upskilling recommendations.
