# AI Resume Screening: Project Report vs. Codebase Alignment Package

**Date:** 29 November 2026  
**Authors:** Ujwal M B (1RI23CS164), Varshita M B (1RI23CS170), Yallavva B Hosur (1RI23CS179), Rahul S C (1RI24CS414)  
**Institution:** R R Institute of Technology, Chikkabanavara, Bangalore - 560090  
**Affiliation:** Visvesvaraya Technological University (VTU), Belagavi - 590018  
**Project Course:** Project Work (BCS786) — Department of Computer Science & Engineering  

---

## Overview

This repository package reconciles the 94-page VTU project report (`report/ZZZZ_merged.pdf`) with the actual implementation in the repository. It addresses:
1. **All 7 Critical Mismatches** (PostgreSQL vs MySQL, Cross-Encoder implementation, FastAPI-only architecture, PDF-only PyMuPDF parser, spaCy-only NLP, single Recruiter portal, and 6-table PostgreSQL schema).
2. **All Important Gaps** (Hybrid scoring formula, deterministic decision thresholds, ATS analyzer, skill gap engine, recruiter-side job recommender, PII redaction, frontend pages, and security corrections).
3. **Evaluation and Testing** (Fully populated 20-row test matrix with actual results and PASS status, verified ML metrics from `model_metrics.json`, and screenshot caption fixes).
4. **Editorial & Formatting Consistency** (Rahul's USN fix `1RI24CS414`, academic year sync, removal of leftover drafting notes, missing mathematical formulas, and 20 complete IEEE citations).

---

## Directory Structure

| File | Content & Purpose |
|---|---|
| [`00_MASTER_AUDIT_AND_CORRECTIONS.md`](file:///Users/ujwal/Desktop/AI-Resume-Screening/docs/report_revisions/00_MASTER_AUDIT_AND_CORRECTIONS.md) | Comprehensive side-by-side audit of report claims vs. code reality. |
| [`01_FRONT_MATTER_REVISED.md`](file:///Users/ujwal/Desktop/AI-Resume-Screening/docs/report_revisions/01_FRONT_MATTER_REVISED.md) | Title page, Certificate, Declaration, Acknowledgement, Abstract, TOC, List of Figures. |
| [`02_CHAPTER_1_TO_3_REVISED.md`](file:///Users/ujwal/Desktop/AI-Resume-Screening/docs/report_revisions/02_CHAPTER_1_TO_3_REVISED.md) | Chapter 1 (Introduction), Chapter 2 (Problem Identification), Chapter 3 (Literature Survey with 20 papers). |
| [`03_CHAPTER_4_REQUIREMENTS_REVISED.md`](file:///Users/ujwal/Desktop/AI-Resume-Screening/docs/report_revisions/03_CHAPTER_4_REQUIREMENTS_REVISED.md) | Software & Hardware tables, functional requirements, single recruiter actor, security claims. |
| [`04_CHAPTER_5_SYSTEM_DESIGN_REVISED.md`](file:///Users/ujwal/Desktop/AI-Resume-Screening/docs/report_revisions/04_CHAPTER_5_SYSTEM_DESIGN_REVISED.md) | System Architecture, Data Flow Diagrams, complete 6-table PostgreSQL schema, Mermaid diagrams. |
| [`05_CHAPTER_6_IMPLEMENTATION_REVISED.md`](file:///Users/ujwal/Desktop/AI-Resume-Screening/docs/report_revisions/05_CHAPTER_6_IMPLEMENTATION_REVISED.md) | Exact mathematical formulas (Hybrid scoring, SBERT, Cross-Encoder, Grader), algorithms, and UI flow. |
| [`06_CHAPTER_7_TESTING_REVISED.md`](file:///Users/ujwal/Desktop/AI-Resume-Screening/docs/report_revisions/06_CHAPTER_7_TESTING_REVISED.md) | Test Cases Table (TC-01 through TC-20) with Actual Results & PASS status, AI model test receipts. |
| [`07_CHAPTER_8_RESULTS_REVISED.md`](file:///Users/ujwal/Desktop/AI-Resume-Screening/docs/report_revisions/07_CHAPTER_8_RESULTS_REVISED.md) | Real ML evaluation metrics (`model_metrics.json`), Confusion Matrix analysis, figure caption fixes. |
| [`08_CHAPTER_9_CONCLUSION_REVISED.md`](file:///Users/ujwal/Desktop/AI-Resume-Screening/docs/report_revisions/08_CHAPTER_9_CONCLUSION_REVISED.md) | Project conclusion, summary of achievements, honest Future Scope (multi-role RBAC, OCR). |
| [`09_REFERENCES_REVISED.md`](file:///Users/ujwal/Desktop/AI-Resume-Screening/docs/report_revisions/09_REFERENCES_REVISED.md) | 20 verified IEEE academic references matching Chapter 3 citations. |

---

## Codebase Hardening Accomplished in this Branch (`align-report-and-code`)

1. **Cross-Encoder Reranker (`backend/app/services/reranker.py`)**:
   - Implemented `cross-encoder/ms-marco-MiniLM-L-6-v2` with Sigmoid normalization to 0–100%.
   - Added candidate reranking (`rerank_candidates`) and job reranking (`rerank_jobs`).
   - Added dedicated `/candidates/rerank` endpoint in `backend/app/routes/candidates.py`.
2. **File Size & Security Validation (`backend/app/routes/resume.py`)**:
   - Added backend validation for `MAX_FILE_SIZE = 10 * 1024 * 1024` (10 MB).
   - Rejects empty uploads and non-PDF files with appropriate HTTP 400 errors.
   - Enforced `require_authentication` on `/resume/upload` and `/dashboard/stats`.
3. **Automated Unit Test Suite (`backend/tests/test_pipeline_unit.py`)**:
   - 27 comprehensive tests covering PII redaction, skill extraction, 100-point rubric, SBERT cosine similarity, screening decisions, Cross-Encoder reranking, and ML classifier.
   - 100% pass rate in 0.35 seconds.
