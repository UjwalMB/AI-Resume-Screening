---
artifact_contract: ce-unified-plan/v1
type: feat
execution: code
plan_id: feat-report-features-implementation
created_at: 2026-11-29T16:25:00Z
status: planned
---

# Unified Implementation Plan: Report Features Alignment for AI Resume Screening

## Goal Capsule

- **Objective**: Transform the AI Resume Screening platform from a single-token recruiter utility into the full 3-role (Job Seeker, Recruiter, Administrator), multi-format (PDF & DOCX), dual-NLP (spaCy + NLTK) AI-assisted talent screening system detailed in the academic project report (`report/ZZZZ_merged.pdf`).
- **Means**:
  1. Extend the PostgreSQL database schema to match Chapter 5.6 (6 core tables including `role` on `users`, `user_id`, `experience`, `location` on `jobs`, `name`, `email`, `phone`, `skills`, `education` on `candidates`, and a dedicated `job_recommendations` table) with backwards-compatible migration.
  2. Implement multi-format document ingestion in `backend/app/services/parser.py` supporting both `.pdf` (PyMuPDF) and `.docx` (`python-docx`), backed by a 10 MB payload validation.
  3. Integrate NLTK (`nltk.tokenize` and `nltk.corpus.stopwords`) alongside spaCy (`en_core_web_sm`) in `backend/app/services/preprocessing.py` for tokenization and noise elimination.
  4. Implement Three-Tier Role-Based Access Control (RBAC) across backend endpoints and frontend routing with role-specific views for Job Seekers (upload, track score, view recommendations), Recruiters (post jobs with experience/location, screen, two-stage Cross-Encoder reranking), and Administrators (user management, audit logs, system performance metrics).
  5. Expand automated unit and integration tests in `backend/tests/` to guarantee pipeline correctness across all formats and roles.
- **Stop Conditions**:
  1. All 3 roles can sign up, log in, and access their respective portals (`/candidate-dashboard`, `/dashboard` for recruiter, `/admin` for administrator) with unauthorized route blocking.
  2. Both PDF and DOCX files upload, extract clean text, redact PII, score against job profiles, and persist into database tables without exception.
  3. Job recommendation engine computes matches, applies Cross-Encoder reranking where selected, and persists recommendations into the `job_recommendations` table.
  4. Recruiter can create jobs specifying title, description, required skills, experience level, and location.
  5. All automated unit tests in `backend/tests/test_pipeline_unit.py` and new test suites pass with 100% green exit code.

---

## Product Contract

### Summary
The academic project report (`report/ZZZZ_merged.pdf`) specifies an AI-powered resume screening and candidate recommendation system designed to serve three distinct personas: **Job Seekers (Candidates)**, **Recruiters**, and **Administrators**. It promises ingestion of both **PDF and DOCX** formats, a **Dual NLP pipeline** combining spaCy and NLTK, a **two-stage ranking architecture** (Bi-Encoder candidate retrieval + Cross-Encoder precision reranking), and a structured 6-table relational database schema. This plan addresses every functional and structural capability defined in the report by implementing the necessary backend services, database schema migrations, API routes, and React frontend portals.

### Problem Frame
Currently, the codebase operates as a single-session recruiter dashboard with a static authorization token. DOCX files are rejected at the route layer, NLTK is not utilized in preprocessing, the database schema lacks `role`, `jobs.experience`, `jobs.location`, and `job_recommendations`, and no user-facing portal exists for candidates or administrators. Aligning the codebase with the report makes the project fully functional, feature-complete, and directly demonstrative of the report's design and architectural specifications.

### Requirements

- **R1: Three-Tier Role-Based Access Control (RBAC)**
  - Support roles: `job_seeker`, `recruiter`, `admin`.
  - Registration endpoint allows role selection (`job_seeker` or `recruiter`).
  - Auth tokens/sessions carry role identity and enforce endpoint access policies.
  - Default administrative credentials or administrative role management allows privileged access.
- **R2: Multi-Format Resume Ingestion (PDF & DOCX)**
  - Accept both `.pdf` and `.docx` file formats up to 10 MB in `/resume/upload` and candidate upload workflows.
  - Parse `.docx` files by extracting paragraphs and table cells into coherent text streams using `python-docx`.
  - Maintain identical downstream preprocessing and grading pipelines regardless of source file format.
- **R3: Dual NLP Pipeline (spaCy + NLTK)**
  - Integrate `nltk.tokenize.sent_tokenize` and `word_tokenize` alongside spaCy's `en_core_web_sm` NER in `backend/app/services/preprocessing.py`.
  - Use NLTK stopword corpora and tokenization filters to refine text extraction before vocabulary matching.
- **R4: Database Schema Alignment (Chapter 5.6)**
  - `users`: add `role` (`VARCHAR(20) DEFAULT 'recruiter'`).
  - `jobs`: add `user_id` (FK to `users`), `experience` (`VARCHAR(50)`), and `location` (`VARCHAR(100)`).
  - `candidates`: support linking `user_id` (FK to `users`, nullable for recruiter direct uploads) and profile fields (`name`, `email`, `phone`, `skills`, `education`).
  - `job_recommendations`: create table (`id SERIAL PRIMARY KEY`, `candidate_id INT REFERENCES candidates(id)`, `job_id INT REFERENCES jobs(id)`, `similarity_score DECIMAL(5,2)`, `created_at TIMESTAMP`).
- **R5: Job Seeker Portal**
  - Candidate Dashboard displaying candidate profile, uploaded resume history, ATS quality evaluation, and top recommended job matches.
  - Dedicated Candidate Resume Upload with immediate ATS feedback and skill match overview.
- **R6: Administrator Portal**
  - Admin Dashboard displaying system overview: total users by role, total resumes processed, total job postings, and screening decisions breakdown.
  - User management interface allowing the administrator to list users, view assigned roles, and manage system accounts.
- **R7: Enhanced Recruiter Portal**
  - Job creation modal/form extended to capture `experience` (e.g. "Entry", "2-5 Years", "Senior") and `location` (e.g. "Remote", "Bengaluru, India").
  - Candidate table and candidate detail page with integrated two-stage Cross-Encoder reranking trigger and ATS score review.
- **R8: Cross-Encoder Reranking Integration**
  - Full end-to-end integration of `backend/app/services/reranker.py` with recruiter candidate list and candidate job matching.

### Actors

- **A1: Job Seeker (Candidate)**: Creates an account, uploads their PDF or DOCX resume, reviews their extracted skills and ATS score, and views matched job recommendations tailored to their profile.
- **A2: Recruiter**: Logs into the platform, creates and manages job postings with required skills, experience, and location, uploads candidate resumes in batch or single mode, evaluates candidate scores, and triggers Cross-Encoder precision reranking.
- **A3: Administrator**: Oversees platform integrity, audits user registrations across roles, monitors database volume, and inspects system performance statistics.

### Scope Boundaries

- **In Scope**:
  - Full backend Python implementation of DOCX parsing (`python-docx`), NLTK preprocessing, RBAC token validation, database schema migrations, and role-specific API routes.
  - Frontend React components, role guards, and navigation for Candidate, Recruiter, and Admin portals.
  - Unit tests covering DOCX ingestion, NLTK sentence/token processing, role authorization, and database persistence.
- **Out of Scope**:
  - External OAuth providers (Google/GitHub SSO) — native email/username password authentication with bcrypt is retained.
  - Live OCR for scanned raster images — PyMuPDF and python-docx text stream extraction is the documented implementation in the report.
  - Third-party job scraping integrations (e.g., LinkedIn API, Indeed API).

---

## Planning Contract

### Key Technical Decisions

- **KTD1: RBAC Token & Role Verification Strategy**
  - *Context*: The system currently uses a static `admin-token` or returns static auth tokens. We must support per-user role verification without breaking existing tests or requiring external Redis infrastructure.
  - *Decision*: Encode role and user identity into a structured auth token (`Bearer <user_id>:<role>:<hash>` or JWT-compatible token) and provide FastAPI dependency helpers (`get_current_user`, `require_role(["recruiter", "admin"])`, `require_candidate`). The env-based admin fallback (`admin`/`admin`) is retained and automatically assigned the `admin` role.
- **KTD2: Unified Document Parser Interface**
  - *Context*: Up to now, only `extract_text_from_pdf` existed in `parser.py`.
  - *Decision*: Create a unified `extract_text(file_path: str) -> str` in `backend/app/services/parser.py`. It inspects the file extension: `.pdf` invokes PyMuPDF, while `.docx` invokes a new `extract_text_from_docx` powered by `python-docx` which iterates through paragraphs and table cells.
- **KTD3: Dual NLP Pipeline (spaCy NER + NLTK Tokenization)**
  - *Context*: The report claims both spaCy and NLTK are utilized in text preprocessing.
  - *Decision*: In `backend/app/services/preprocessing.py`, use NLTK's `sent_tokenize` and `word_tokenize` for grammatical boundary detection and stopword normalization, while retaining spaCy's `en_core_web_sm` for Named Entity Recognition (NER) to redact names, emails, and phone numbers while protecting technical skills.
- **KTD4: Backward-Compatible Database Migration**
  - *Context*: Running installations may have existing data in `evaluations`, `candidates`, and `jobs`.
  - *Decision*: Provide both an updated `backend/init.sql` (for fresh database initializations) and a safe migration script `backend/app/db/migrate_schema.py` (`ALTER TABLE ... ADD COLUMN IF NOT EXISTS ...`) that ensures zero data loss and idempotency across development, Docker, and CI environments.
- **KTD5: Role-Gated Frontend Navigation & Routing**
  - *Context*: The React SPA currently routes all authenticated users to `/dashboard`.
  - *Decision*: Extend `frontend/src/components/ProtectedRoute.jsx` to accept allowed roles (e.g., `allowedRoles={['recruiter', 'admin']}`). Store `{ token, username, role, userId }` in `localStorage`. Update `Navbar.jsx` to dynamically render role-specific navigation items and redirect Job Seekers to `/candidate-dashboard`, Recruiters to `/dashboard`, and Admins to `/admin`.

---

## Implementation Units

### U1: Database Schema Expansion & Migration
- **Description**: Update `backend/init.sql` and implement `backend/app/db/migrate_schema.py` to add required columns and tables per Chapter 5.6 of the report.
- **Files**:
  - `backend/init.sql` (modify)
  - `backend/app/db/migrate_schema.py` (create)
  - `backend/app/database.py` (modify to run migrations on startup or provide runner)
- **Detailed Steps**:
  1. In `backend/init.sql`:
     - Add `role VARCHAR(20) NOT NULL DEFAULT 'recruiter'` to `users` table.
     - Add `user_id INTEGER REFERENCES users(id) ON DELETE SET NULL`, `experience VARCHAR(50)`, and `location VARCHAR(100)` to `jobs` table.
     - Add `user_id INTEGER REFERENCES users(id) ON DELETE SET NULL`, `name VARCHAR(100)`, `email VARCHAR(100)`, `phone VARCHAR(50)`, `skills TEXT`, `education TEXT` to `candidates` table.
     - Create table `job_recommendations` (`id SERIAL PRIMARY KEY`, `candidate_id INTEGER REFERENCES candidates(id) ON DELETE CASCADE`, `job_id INTEGER REFERENCES jobs(id) ON DELETE CASCADE`, `similarity_score DECIMAL(5,2)`, `created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP`).
  2. Implement `backend/app/db/migrate_schema.py` using `ALTER TABLE ... ADD COLUMN IF NOT EXISTS` and `CREATE TABLE IF NOT EXISTS` for seamless migration on existing databases.
- **Acceptance Criteria**: Running `python -m app.db.migrate_schema` executes cleanly; queries against all new columns and `job_recommendations` table succeed.

### U2: Dependencies & Dual NLP Engine (NLTK Tokenization + spaCy NER)
- **Description**: Add `nltk` and `python-docx` to `backend/requirements.txt`, ensure offline resilience, and integrate NLTK tokenization with spaCy NER in `backend/app/services/preprocessing.py`.
- **Files**:
  - `backend/requirements.txt` (modify)
  - `backend/app/services/preprocessing.py` (modify)
- **Detailed Steps**:
  1. Add `python-docx==1.1.2` and `nltk==3.9.1` to `backend/requirements.txt`.
  2. In `backend/app/services/preprocessing.py`:
     - Import `nltk` and safe download/load wrappers for `punkt`, `punkt_tab`, and `stopwords`.
     - Implement `tokenize_text_nltk(text)` and `remove_stopwords_nltk(text)`.
     - Update `split_into_sentences(text)` to use `nltk.sent_tokenize` with a graceful fallback to regex/spaCy if NLTK data is unavailable offline.
     - Maintain existing PII entity redaction with technical term protection (`__TECH_i__`).
- **Acceptance Criteria**: Text preprocessing correctly splits sentences using NLTK and filters stopwords while keeping spaCy entity redaction intact.

### U3: Multi-Format Resume Parser (DOCX Ingestion with python-docx)
- **Description**: Extend `backend/app/services/parser.py` with `extract_text_from_docx` and a unified `extract_text` entry point. Update `/resume/upload` route to accept `.docx` files.
- **Files**:
  - `backend/app/services/parser.py` (modify)
  - `backend/app/routes/resume.py` (modify)
- **Detailed Steps**:
  1. In `backend/app/services/parser.py`:
     - Implement `extract_text_from_docx(file_path: str) -> str`: open with `docx.Document`, iterate through paragraphs, iterate through table rows and cells, join with double newlines, and return extracted text.
     - Implement `extract_text(file_path: str) -> str`: inspect extension; dispatch to `extract_text_from_pdf` or `extract_text_from_docx`.
  2. In `backend/app/routes/resume.py`:
     - Modify extension check at line 355: allow `.pdf` and `.docx`.
     - Replace `extract_text_from_pdf(file_path)` with `extract_text(file_path)`.
     - If candidate is authenticated as `job_seeker`, link candidate record to `user_id`.
- **Acceptance Criteria**: A `.docx` resume file uploads through `/resume/upload`, extracts text accurately, and produces complete ATS score and screening decisions.

### U4: Multi-Role Authentication Backend (Job Seeker, Recruiter, Admin)
- **Description**: Enhance auth service and routes to support role selection on signup, user-specific auth sessions, role validation dependencies, and admin user management.
- **Files**:
  - `backend/app/auth.py` (modify)
  - `backend/app/routes/auth.py` (modify)
  - `backend/app/models/schemas.py` (modify/create models if needed)
- **Detailed Steps**:
  1. In `backend/app/auth.py`:
     - Support token generation and decoding with `user_id`, `username`, and `role`.
     - Provide `get_current_user` dependency returning `{ "user_id": int, "username": str, "role": str }`.
     - Provide `require_roles(roles: list[str])` dependency factory for endpoint protection.
  2. In `backend/app/routes/auth.py`:
     - Update `SignupRequest` to accept `role: str = "recruiter"` (validating `"job_seeker"`, `"recruiter"`, or `"admin"`).
     - Store `role` in `users` table upon signup.
     - On login, return `{ "authenticated": True, "token": token, "username": username, "role": role, "user_id": id }`.
     - Add endpoint `GET /auth/me` to verify active token credentials and current user role.
- **Acceptance Criteria**: Users can sign up as `job_seeker` or `recruiter`; logins return the exact role and user ID; endpoints can enforce role restrictions.

### U5: Job Seeker Endpoints & Service (Candidate Profile & Job Recommendations)
- **Description**: Build backend endpoints allowing Job Seekers to view their profile, uploaded resumes, ATS scores, and personalized job recommendations stored in `job_recommendations`.
- **Files**:
  - `backend/app/routes/candidates.py` (modify)
  - `backend/app/services/database_service.py` (modify)
  - `backend/app/services/job_recommender.py` (modify to persist recommendations)
- **Detailed Steps**:
  1. In `backend/app/services/database_service.py`:
     - Add `save_job_recommendation(candidate_id, job_id, score)` and `get_candidate_recommendations(candidate_id)`.
     - Add `get_candidate_by_user_id(user_id)`.
  2. In `backend/app/routes/candidates.py`:
     - Add `GET /candidates/portal/me`: returns logged-in candidate profile, latest resume text, ATS score, matched skills, missing skills, and stored job recommendations.
     - Add `POST /candidates/portal/recommendations`: computes top matching jobs using `recommend_jobs` (with optional Cross-Encoder reranking) and persists them to `job_recommendations`.
- **Acceptance Criteria**: An authenticated `job_seeker` can fetch their candidate profile and view saved job recommendations.

### U6: Administrator Endpoints & Service (User Management & Analytics)
- **Description**: Build administrative backend endpoints for user management, role modification, system audits, and screening metrics.
- **Files**:
  - `backend/app/routes/admin.py` (create)
  - `backend/app/main.py` (register admin router)
- **Detailed Steps**:
  1. Create `backend/app/routes/admin.py`:
     - `GET /admin/users`: lists all registered users with ID, username, role, created_at, and associated candidate/job counts (protected by `require_roles(['admin'])`).
     - `PUT /admin/users/{user_id}/role`: updates a user's role (`job_seeker`, `recruiter`, `admin`).
     - `DELETE /admin/users/{user_id}`: safely removes a user and their associated records.
     - `GET /admin/stats`: system-wide metrics (total users by role, total resumes, total jobs, decision breakdown, ML model performance).
  2. Register router in `backend/app/main.py`.
- **Acceptance Criteria**: Admin user can list users, change roles, and view system analytics; unauthorized non-admin requests receive HTTP 403 Forbidden.

### U7: Recruiter Jobs Enhancement (Experience, Location & Job Creator)
- **Description**: Update job creation and retrieval endpoints to incorporate `experience` and `location` fields as well as recruiter user association.
- **Files**:
  - `backend/app/routes/jobs.py` (modify)
- **Detailed Steps**:
  1. In `backend/app/routes/jobs.py`:
     - Update `JobCreate` model to include `experience: Optional[str] = "Entry Level"` and `location: Optional[str] = "Remote"`.
     - Update `POST /jobs/create` to accept `user_id` from current recruiter token and insert `experience` and `location`.
     - Update `GET /jobs` and `GET /jobs/{id}` to return `experience`, `location`, and `user_id`.
- **Acceptance Criteria**: Jobs created via `/jobs/create` persist and return experience and location attributes.

### U8: Frontend Authentication & Navigation (Signup Role Selection & Role Guard)
- **Description**: Add role selection to the Signup UI, store `role` in local storage, implement role-based route protection, and render dynamic navigation links in the header.
- **Files**:
  - `frontend/src/pages/Signup.jsx` (modify)
  - `frontend/src/pages/Login.jsx` (modify to store role)
  - `frontend/src/components/Navbar.jsx` (modify)
  - `frontend/src/components/ProtectedRoute.jsx` (modify)
  - `frontend/src/App.jsx` (modify routes)
- **Detailed Steps**:
  1. In `frontend/src/pages/Signup.jsx`:
     - Add a clean role selector (radio buttons or select dropdown: "Job Seeker / Candidate", "Recruiter").
     - Send `role` to `/auth/signup`.
  2. In `frontend/src/pages/Login.jsx`:
     - Store `response.data.role` in `localStorage.setItem("role", role)`.
     - Redirect `job_seeker` to `/candidate-dashboard`, `recruiter` to `/dashboard`, `admin` to `/admin`.
  3. In `frontend/src/components/Navbar.jsx`:
     - Conditionally display navigation links based on `role`:
       - Job Seeker: "My Profile", "Upload Resume", "Job Matches".
       - Recruiter: "Dashboard", "Jobs", "Upload Resume", "Candidates".
       - Admin: "Overview", "User Management", "Jobs", "Candidates".
  4. In `frontend/src/components/ProtectedRoute.jsx`:
     - Accept optional prop `allowedRoles={['recruiter', 'admin']}` and redirect unauthorized roles to their default home view.
- **Acceptance Criteria**: Signing up as a Job Seeker redirects directly to the Candidate Portal with appropriate navbar links; recruiters access the Recruiter Dashboard; unauthorized page visits redirect cleanly.

### U9: Frontend Job Seeker Portal (Dashboard, Resume Upload, Recommendations)
- **Description**: Build dedicated candidate views where job seekers can upload their resume (PDF or DOCX), view their ATS score breakdown, review extracted skills, and browse recommended jobs.
- **Files**:
  - `frontend/src/pages/CandidateDashboard.jsx` (create)
  - `frontend/src/pages/CandidateDashboard.css` (create)
  - `frontend/src/App.jsx` (register `/candidate-dashboard` route)
- **Detailed Steps**:
  1. Create `CandidateDashboard.jsx`:
     - Display candidate profile header and candidate code.
     - Section 1: Upload / Re-upload Resume (supports drag-and-drop for PDF and DOCX).
     - Section 2: Resume Quality & ATS Score Grader (score dial, formatting feedback, section completeness).
     - Section 3: Skill Gap Analysis (matched skills badges, missing skills badges, learning recommendations).
     - Section 4: Recommended Jobs Card Grid (job title, experience, location, similarity score, match explanation, and "Apply / View Details" modal).
  2. Link route in `frontend/src/App.jsx` with `allowedRoles={['job_seeker', 'admin']}`.
- **Acceptance Criteria**: Job seeker can upload a DOCX resume, see their ATS score and skill gaps, and explore recommended jobs with similarity scores.

### U10: Frontend Administrator Portal (User Management, Audit, Metrics)
- **Description**: Build an Admin Portal view where administrators can view all registered users, adjust user roles, inspect system health, and view screening statistics.
- **Files**:
  - `frontend/src/pages/AdminDashboard.jsx` (create)
  - `frontend/src/pages/AdminDashboard.css` (create)
  - `frontend/src/App.jsx` (register `/admin` route)
- **Detailed Steps**:
  1. Create `AdminDashboard.jsx`:
     - System Metric Cards: Total Users, Total Resumes, Total Jobs, Shortlist Rate.
     - User Management Table: User ID, Username, Current Role, Created At, Role Dropdown selector to change role, and Delete action button.
     - System Screening Audit Log: Recent candidate screening decisions with status pills.
  2. Link route in `frontend/src/App.jsx` with `allowedRoles={['admin']}`.
- **Acceptance Criteria**: Admin portal renders system metrics, lists all users, and enables updating user roles with immediate UI feedback.

### U11: Frontend Recruiter Portal Upgrades (Experience, Location, Cross-Encoder Rerank Trigger)
- **Description**: Enhance the Recruiter Job Posting modal with `experience` and `location` inputs. Add DOCX support to `UploadResume.jsx` dropzone. Add a "Rerank with Cross-Encoder" button to `Candidates.jsx`.
- **Files**:
  - `frontend/src/pages/Jobs.jsx` (modify)
  - `frontend/src/pages/UploadResume.jsx` (modify dropzone accept `.pdf,.docx`)
  - `frontend/src/pages/Candidates.jsx` (modify to add rerank button)
- **Detailed Steps**:
  1. In `frontend/src/pages/UploadResume.jsx`:
     - Update file input `accept=".pdf,.docx,application/pdf,application/vnd.openxmlformats-officedocument.wordprocessingml.document"`.
     - Update helper text to "Upload PDF or DOCX resume (max 10MB)".
  2. In `frontend/src/pages/Jobs.jsx`:
     - Add inputs for `experience` (e.g. "1-3 Years", "3-5 Years") and `location` (e.g. "Bengaluru, India", "Remote").
     - Display experience and location tags on job cards.
  3. In `frontend/src/pages/Candidates.jsx`:
     - Add a "Rerank with Cross-Encoder" button in the candidate list header.
     - Clicking calls `/candidates/rerank` and updates candidate rankings with precision cross-encoder scores.
- **Acceptance Criteria**: Recruiter can post jobs with experience/location, upload DOCX files, and trigger Cross-Encoder reranking from the UI.

### U12: End-to-End Verification & Automated Test Suite Updates
- **Description**: Expand `backend/tests/test_pipeline_unit.py` and create `backend/tests/test_report_features.py` to verify DOCX parsing, NLTK tokenization, RBAC role guard, and candidate recommendation persistence.
- **Files**:
  - `backend/tests/test_report_features.py` (create)
  - `backend/tests/test_pipeline_unit.py` (modify/verify)
- **Detailed Steps**:
  1. In `test_report_features.py`:
     - Test 1: DOCX generation with `docx.Document` and parsing via `extract_text_from_docx`.
     - Test 2: NLTK sentence tokenization and stopword removal accuracy.
     - Test 3: Multi-role authentication token creation and role verification dependencies.
     - Test 4: Job creation with experience and location fields.
     - Test 5: Candidate recommendation persistence into `job_recommendations`.
     - Test 6: Cross-Encoder reranking on candidate batch.
  2. Run full pytest suite across both test files.
- **Acceptance Criteria**: 100% of tests pass cleanly.

---

## Verification Contract

### Automated Test Plan
- Run `pytest backend/tests/test_pipeline_unit.py` to confirm zero regressions in existing scoring, SBERT similarity, PII redaction, and ATS grading.
- Run `pytest backend/tests/test_report_features.py` to verify:
  1. DOCX parser extracts paragraphs and tables identical to text expectations.
  2. NLTK tokenization splits complex sentences and normalizes stopwords.
  3. Role-based endpoint guards allow authorized roles and return 401/403 for unauthorized requests.
  4. Database schema migration runs idempotently.
  5. Candidate recommendation queries insert and fetch records from `job_recommendations`.

### Manual End-to-End Verification Checklist
1. **Signup & RBAC**:
   - Register user `jobseeker1` with role `job_seeker`. Verify redirect to `/candidate-dashboard`.
   - Register user `recruiter1` with role `recruiter`. Verify redirect to `/dashboard`.
   - Log in as admin (`admin`/`admin`). Verify access to `/admin` and ability to view users.
2. **Multi-Format Ingestion**:
   - Upload a test `.docx` resume. Verify text extraction, PII redaction, ATS score calculation, and evaluation persistence.
   - Upload a test `.pdf` resume. Verify consistent scoring format.
3. **Job Posting**:
   - Post a job with `experience: "3+ years"` and `location: "Bengaluru, Hybrid"`. Verify fields appear on the Jobs page and in database.
4. **Candidate Recommendations**:
   - As `jobseeker1`, view recommended jobs matching extracted skills and SBERT similarity.
5. **Cross-Encoder Reranking**:
   - As `recruiter1`, click "Rerank with Cross-Encoder" on the Candidates page. Verify candidate ranking updates with Cross-Encoder scores.

---

## Definition of Done

- [ ] All 6 database tables from Chapter 5.6 (`users`, `jobs`, `candidates`, `resumes`, `evaluations`, `job_recommendations`) exist with matching columns and foreign keys.
- [ ] Database migration script runs cleanly and preserves existing data.
- [ ] Backend supports both PDF and DOCX resume uploads with 10 MB size limit.
- [ ] NLTK tokenization and stopwords are actively integrated with spaCy NER in text preprocessing.
- [ ] Three distinct user roles (`job_seeker`, `recruiter`, `admin`) are supported across backend authentication and frontend navigation.
- [ ] Job Seeker portal allows candidates to view their profile, ATS score, and job recommendations.
- [ ] Recruiter portal allows posting jobs with experience/location and triggering Cross-Encoder reranking.
- [ ] Administrator portal allows managing users and reviewing system screening analytics.
- [ ] All automated unit and integration tests pass without error.
