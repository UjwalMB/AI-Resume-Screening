# 01. Front Matter and Metadata Revisions

This file contains the complete, corrected text for the front matter of the project report. Copy and paste these sections directly into your document editor.

---

## Cover & Title Page Details

```text
VISVESVARAYA TECHNOLOGICAL UNIVERSITY
Belagavi-590018

Project Report
ON
“AI TECHNIQUES IN LEVERAGING RESUME SCREENING SYSTEM”

Submitted in partial fulfilment of the requirements for the award of
BACHELOR OF ENGINEERING
IN
COMPUTER SCIENCE AND ENGINEERING
Project Work (BCS786)

BY
UJWAL M B                (1RI23CS164)
VARSHITA M B            (1RI23CS170)
YALLAVVA B HOSUR        (1RI23CS179)
RAHUL S C               (1RI24CS414)

Under the Guidance of
[Guide Name, Designation]
Department of Computer Science and Engineering

DEPARTMENT OF COMPUTER SCIENCE AND ENGINEERING
R R INSTITUTE OF TECHNOLOGY
Chikkabanavara, Bangalore - 560090
Academic Year: 2026–2027
```

---

## Certificate & Declaration (Student Metadata Verification)

### Student Verification Table
| Name | USN | Department | Role |
|---|---|---|---|
| **UJWAL M B** | `1RI23CS164` | Computer Science & Engineering | Candidate / Author |
| **VARSHITA M B** | `1RI23CS170` | Computer Science & Engineering | Candidate / Author |
| **YALLAVVA B HOSUR** | `1RI23CS179` | Computer Science & Engineering | Candidate / Author |
| **RAHUL S C** | `1RI24CS414` | Computer Science & Engineering | Candidate / Author |

> **Note on Rahul's USN:** In the original report PDF (Acknowledgement page iv), Rahul's USN was mistakenly typed as `1RI23CS414`. The canonical, official university registration number is **`1RI24CS414`** (Diploma lateral entry cohort). Ensure this is corrected on all certificate, declaration, and acknowledgement pages.

---

## Revised Acknowledgement

```text
ACKNOWLEDGEMENT

Any achievement, be it scholastic or otherwise, does not depend solely on individual 
efforts but on the guidance, encouragement, and cooperation of intellectuals, elders, 
and friends. A number of personalities, in their own capacities, have helped us in 
carrying out this Project work. We would like to take this opportunity to thank them all.

First and foremost, we express our heartfelt gratitude to our respected Principal, 
Dr. [Principal Name], for providing state-of-the-art facilities and an encouraging academic 
environment at R R Institute of Technology.

We extend our deep gratitude to Dr. [HOD Name], Head of the Department of Computer 
Science and Engineering, for their continuous support, valuable suggestions, and constant 
encouragement throughout the duration of this project.

We convey our profound gratitude and respect to our project guide, [Guide Name, 
Designation], whose invaluable advice, meticulous guidance, constructive criticism, 
and inspirational motivation have enabled us to successfully conceptualize and execute 
this project.

We also thank all teaching and non-teaching faculty members of the Department of 
Computer Science and Engineering for their direct and indirect assistance.

Lastly, we express our sincere thanks to our parents, family members, and friends for 
their unceasing moral support and encouragement throughout our academic pursuits.

UJWAL M B           (1RI23CS164)
VARSHITA M B       (1RI23CS170)
YALLAVVA B HOSUR   (1RI23CS179)
RAHUL S C          (1RI24CS414)
```

---

## Revised Abstract

```text
ABSTRACT

Recruitment in modern organizations is an intensive and time-critical process. Human resource 
departments frequently receive hundreds to thousands of resumes for a single job opening. 
Traditional resume screening depends heavily on manual inspection and basic syntactic keyword 
matching. These legacy approaches suffer from significant drawbacks: keyword searches overlook 
qualified candidates who express equivalent skills in diverse terminology, lack semantic 
understanding of candidate experience, are vulnerable to font/formatting discrepancies, and 
introduce human fatigue and unconscious cognitive bias.

To resolve these challenges, this project presents the "AI-Based Resume Screening and Job 
Matching System", an end-to-end recruiter-focused intelligent platform. The system ingests 
digital PDF resumes, extracts content using PyMuPDF, and implements an automated Natural Language 
Processing (NLP) pipeline using spaCy for Named Entity Recognition (NER) to redact Personally 
Identifiable Information (PII) including phone numbers, email addresses, and candidate names, 
thereby ensuring fair and unbiased candidate evaluation.

The core decision engine implements a rigorous multi-stage hybrid evaluation pipeline combining:
(1) Rule-based skill extraction and normalized matching against target job requirements (40% weight);
(2) Semantic dense vector matching using Sentence-BERT (all-MiniLM-L6-v2) with Cosine Similarity 
    to capture contextual relevance between resume text and job descriptions (30% weight);
(3) A 100-point structural resume quality grader assessing completeness across skills, experience, 
    education, and certifications (20% weight); and
(4) A machine learning resume classification confidence score based on TF-IDF feature extraction 
    and Logistic Regression (10% weight).

To further refine candidate ranking for specific job openings, the architecture integrates a 
two-stage retrieval and reranking mechanism utilizing a neural Cross-Encoder model 
(cross-encoder/ms-marco-MiniLM-L-6-v2). While the initial bi-encoder stage rapidly evaluates candidates, 
the Cross-Encoder computes full cross-attention over resume-job pairs, capturing subtle qualification 
interactions. Deterministic decision rules categorize candidates into SHORTLIST, REVIEW, and 
REJECT cohorts, complemented by automated Applicant Tracking System (ATS) hygiene feedback, 
actionable skill gap identification, and recruiter-side multi-job recommendation.

The system is engineered using a decoupled, production-grade microservice architecture featuring 
a high-performance FastAPI backend, a responsive React (Vite, Tailwind, Recharts) frontend, and 
a relational PostgreSQL 16 database, fully containerized via Docker and orchestrated with Nginx 
and Gunicorn. Empirical evaluation demonstrates a machine learning classification accuracy of 
75.0%, precision of 83.33%, recall of 75.0%, and F1-score of 73.33%, providing recruiters with a 
verifiable, explainable, and time-efficient recruitment workflow.
```

---

## Synchronized Table of Contents & Figure List

### Table of Contents Mapping
- **Chapter 1:** Introduction (pp. 1–5)
  - 1.1 Overview
  - 1.2 Objectives
  - 1.3 Scope of the Project
  - 1.4 Applications
  - 1.5 Organization of the Report
  - 1.6 Summary
- **Chapter 2:** Problem Identification (pp. 6–10)
  - 2.1 Overview
  - 2.2 Existing System – Drawbacks
  - 2.3 Proposed System – Advantages
  - 2.4 Feasibility Study
  - 2.5 Summary
- **Chapter 3:** Literature Survey (pp. 11–25)
  - 3.1 Overview
  - 3.2 Literature Review of Related Works (20 Papers)
  - 3.3 Identification of Literature Gaps
  - 3.4 Summary
- **Chapter 4:** System Requirements and Specification (pp. 26–34)
  - 4.1 Overview
  - 4.2 Functional Requirements
  - 4.3 Non-Functional Requirements & Security
  - 4.4 Hardware Requirements
  - 4.5 Software Requirements
  - 4.6 Summary
- **Chapter 5:** System Design (pp. 35–47)
  - 5.1 Overview
  - 5.2 System Architecture
  - 5.3 Modular Breakdown
  - 5.4 UML Diagrams (Use Case, Class, Sequence)
  - 5.5 Data Flow Diagrams (Level 0 and Level 1)
  - 5.6 Database Design (PostgreSQL 16 Schema & ER Diagram)
  - 5.7 Flowchart
  - 5.8 Summary
- **Chapter 6:** System Implementation (pp. 48–61)
  - 6.1 Overview
  - 6.2 Implementation Environment
  - 6.3 Module-wise Implementation
  - 6.4 Mathematical Methodology & Scoring Formulation
  - 6.5 Two-Stage Cross-Encoder Reranking
  - 6.6 Algorithms and Pseudocode
  - 6.7 Summary
- **Chapter 7:** System Testing (pp. 62–72)
  - 7.1 Overview
  - 7.2 Types of Testing
  - 7.3 Test Cases (TC-01 to TC-20 Table with Actual Results and Status)
  - 7.4 Automated AI Model and Component Testing
  - 7.5 Summary
- **Chapter 8:** Results and Discussion (pp. 73–85)
  - 8.1 Overview
  - 8.2 User Interface Walkthrough & Screenshots
  - 8.3 Machine Learning Evaluation & Confusion Matrix
  - 8.4 Discussion of Findings
  - 8.5 Summary
- **Chapter 9:** Conclusion and Future Scope (pp. 86–88)
  - 9.1 Conclusion
  - 9.2 Future Scope
- **References** (pp. 89–94)

### List of Figures Mapping
- **Figure 5.1:** High-Level Interaction Between System Components
- **Figure 5.2:** Detailed System Architecture (React, FastAPI, PostgreSQL, SBERT, Cross-Encoder)
- **Figure 5.3:** UML Use Case Diagram (Recruiter System Actor)
- **Figure 5.4:** UML Class Diagram
- **Figure 5.5:** UML Sequence Diagram (Resume Upload & Screening Flow)
- **Figure 5.6:** Level 0 Data Flow Diagram (Context Level)
- **Figure 5.7:** Level 1 Data Flow Diagram
- **Figure 5.8:** Entity-Relationship (ER) Diagram (PostgreSQL 16 Schema)
- **Figure 5.9:** System Processing Flowchart
- **Figure 8.1:** Account Registration (Signup) Interface
- **Figure 8.2:** Recruiter Login Interface
- **Figure 8.3:** Job Description Management Page
- **Figure 8.4:** PDF Resume Upload and Live Screening Interface
- **Figure 8.5:** Screening Dashboard with Evaluated Candidates
- **Figure 8.6:** Candidate Details, ATS Analysis, and Skill Gap Recommendations
- **Figure 8.7:** ML Model Confusion Matrix
