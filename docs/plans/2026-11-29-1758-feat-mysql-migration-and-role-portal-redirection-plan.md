---
artifact_contract: ce-unified-plan/v1
type: feat
execution: code
plan_id: feat-mysql-migration-and-role-portal-redirection
created_at: 2026-11-29T17:58:00Z
status: planned
---

# Unified Implementation Plan: MySQL Database Migration & Role-Based Portal Redirection

## Goal Capsule

- **Objective**: 
  1. Fix the authentication and routing architecture so that logging in as a Job Seeker strictly routes to and displays the Job Seeker (Candidate) portal, while logging in as a Recruiter routes to and displays the Recruiter portal, with root navigation (`/`) dynamically role-gated.
  2. Strictly migrate the database layer from PostgreSQL to **MySQL 8.0**, fully aligning the implementation with the academic project report's methodology and architecture (Chapters 4.5, 5.2, 5.6, 6.2, 8, and 9).
  3. Ensure all technologies specified in the report (FastAPI, React + Vite, MySQL 8.0, spaCy + NLTK, SBERT, Cross-Encoder, PyMuPDF, python-docx, bcrypt) are fully active, interoperable, and verified.
- **Means**:
  1. Frontend portal isolation: Add a dual-portal role switcher to `Login.jsx` (`🎓 Job Seeker Portal` vs `👔 Recruiter Portal`), create an intelligent `RootRedirect` component at `/` that dispatches users to their respective dashboards based on authenticated role, update `Navbar.jsx` branding, and prevent cross-portal access.
  2. MySQL database engine: Add `PyMySQL` and `cryptography` to `backend/requirements.txt`, update `backend/app/database.py` to establish connection with MySQL on port 3306, and provide configurable environment variables (`MYSQL_HOST`, `MYSQL_PORT`, `MYSQL_USER`, `MYSQL_PASSWORD`, `MYSQL_DATABASE`).
  3. Schema & query alignment: Convert `backend/init.sql` to MySQL 8.0 syntax (`backend/init_mysql.sql`) utilizing `AUTO_INCREMENT`, replace PostgreSQL `RETURNING id` with `cursor.lastrowid`, and convert PostgreSQL filter aggregates (`COUNT(*) FILTER (WHERE ...)`) to standard MySQL `COUNT(CASE WHEN ... THEN 1 END)`.
  4. Docker Compose update: Replace `postgres:16-alpine` with `mysql:8.0` in `docker-compose.yml` with health checks on port 3306.
  5. Automated verification: Add comprehensive unit tests in `backend/tests/test_mysql_and_portals.py` to verify MySQL queries, role redirection logic, and end-to-end portal separation.
- **Stop Conditions**:
  1. A user logging in as a Job Seeker lands exclusively on the Candidate Portal (`/candidate-dashboard`) and cannot accidentally see or navigate to the Recruiter dashboard.
  2. A user logging in as a Recruiter lands on the Recruiter Portal (`/dashboard`), with active job creation, screening, and candidate ranking.
  3. All database operations (user authentication, candidate profile, resume extraction, ATS grading, job recommendations, and skill gaps) persist to and query from **MySQL 8.0**.
  4. All 39+ automated tests and new MySQL/portal test suites pass with zero errors.

---

## Product Contract

### Summary
The user identified two critical alignment issues:
1. When logging in as a Job Seeker, the website currently exhibits redirection/routing bugs where the Recruiter portal or recruiter header elements are shown instead of the dedicated Job Seeker portal.
2. The project must strictly use **MySQL** as specified in the report's methodology (Chapters 4.5, 5.2, 5.6, 6.2, and Figs 5.1/5.2), replacing PostgreSQL while preserving all ML, NLP, and two-stage neural ranking features.

### Problem Frame
The current frontend application defines the root route `/` as the Recruiter `<Dashboard />`. If an authenticated Job Seeker visits `http://localhost:5173/`, or if a user logs in via a generic login screen without explicit portal framing, they are exposed to recruiter-specific views or confusing redirects. Furthermore, the backend database service is coupled to PostgreSQL via `psycopg`, contradicting the report's explicit methodology designating MySQL 8.0.

### Requirements

- **R1: Strict Role-Based Portal Separation & Navigation**
  - The login interface (`/login`) must offer explicit portal selection: **"Job Seeker Portal"** vs **"Recruiter Portal"** (and administrative access).
  - When logging into the Job Seeker Portal, validate that the account is authorized as `job_seeker` and navigate directly to `/candidate-dashboard`.
  - When logging into the Recruiter Portal, validate that the account is authorized as `recruiter` and navigate directly to `/dashboard`.
  - Visiting the root route `/` must dynamically inspect the active session role:
    - `job_seeker` $\rightarrow$ redirect to `/candidate-dashboard`
    - `recruiter` $\rightarrow$ render `/dashboard`
    - `admin` $\rightarrow$ render `/admin`
    - unauthenticated $\rightarrow$ redirect to `/login`
  - The navigation bar brand link ("AI Resume Screening") must link to the user's appropriate portal rather than defaulting to recruiter views.
- **R2: Strict MySQL 8.0 Database Integration**
  - Implement a MySQL connection provider in `backend/app/database.py` using `PyMySQL`.
  - Support standard connection parameters: `MYSQL_HOST` (default `localhost`), `MYSQL_PORT` (default `3306`), `MYSQL_USER` (default `root` / `ujwal`), `MYSQL_PASSWORD`, and `MYSQL_DATABASE` (default `resume_screening`).
  - Update `docker-compose.yml` to replace the `postgres` service with an official `mysql:8.0` container.
- **R3: MySQL Schema & Query Syntax Compliance**
  - Create `backend/init_mysql.sql` with all 6 tables from Chapter 5.6:
    1. `users` (`id INT AUTO_INCREMENT PRIMARY KEY`, `username`, `password_hash`, `role`, `created_at`)
    2. `jobs` (`id INT AUTO_INCREMENT PRIMARY KEY`, `user_id`, `title`, `description`, `required_skills`, `experience`, `location`, `created_at`)
    3. `candidates` (`id INT AUTO_INCREMENT PRIMARY KEY`, `user_id`, `candidate_code`, `name`, `email`, `phone`, `skills`, `education`, `created_at`)
    4. `resumes` (`id INT AUTO_INCREMENT PRIMARY KEY`, `candidate_id`, `filename`, `raw_text LONGTEXT`, `redacted_text LONGTEXT`, `created_at`)
    5. `evaluations` / `screening_results` (`id INT AUTO_INCREMENT PRIMARY KEY`, `resume_id`, `job_id`, `score`, `match_percentage`, `summary`, `decision`, `ml_prediction`, `ml_confidence`, `created_at`)
    6. `job_recommendations` (`id INT AUTO_INCREMENT PRIMARY KEY`, `candidate_id`, `job_id`, `similarity_score`, `created_at`)
    7. `candidate_skill_gaps` (`id INT AUTO_INCREMENT PRIMARY KEY`, `candidate_id`, `matched_skills`, `missing_skills`, `recommendations`, `created_at`)
  - Refactor all backend SQL queries:
    - Replace PostgreSQL-specific `RETURNING id` with standard MySQL `cursor.lastrowid`.
    - Replace PostgreSQL filter expressions `COUNT(*) FILTER (WHERE decision = 'SHORTLIST')` with MySQL `COUNT(CASE WHEN decision = 'SHORTLIST' THEN 1 END)`.
    - Replace `ON CONFLICT` with MySQL `INSERT IGNORE` or `ON DUPLICATE KEY UPDATE`.
- **R4: Full Report Tech Stack Verification**
  - FastAPI (REST API), React (Frontend SPA), MySQL 8.0 (Relational Database), spaCy + NLTK (NLP & tokenization), SBERT (Bi-Encoder embeddings), Cross-Encoder (`ms-marco-MiniLM-L-6-v2` reranking), PyMuPDF + python-docx (PDF/DOCX ingestion), and bcrypt (password hashing).

### Actors

- **A1: Job Seeker (Candidate)**: Chooses "Job Seeker Portal" on login/signup, lands on `/candidate-dashboard`, uploads PDF/DOCX resume, inspects ATS score, and browses personalized recommended jobs.
- **A2: Recruiter**: Chooses "Recruiter Portal" on login, posts jobs with experience and location, uploads resumes for batch screening, and triggers Cross-Encoder precision candidate reranking.
- **A3: Administrator**: Monitors system metrics, manages registered user accounts across roles, and inspects screening analytics.

### Scope Boundaries

- **In Scope**:
  - Frontend portal separation: Role selector in Login, root `/` route dispatcher, navbar isolation, and candidate protection.
  - Backend MySQL database driver, schema initialization, migration script, and query refactoring.
  - Docker Compose configuration for MySQL 8.0.
  - Automated tests validating MySQL compatibility and role-based portal separation.
- **Out of Scope**:
  - Live third-party job board scraping (LinkedIn API / Indeed).
  - External OAuth providers (native email/password + bcrypt authentication is retained).

---

## Planning Contract

### Key Technical Decisions

- **KTD1: Explicit Portal Selector on Login & Root Route Dispatcher**
  - *Context*: Currently `/login` does not indicate which portal the user is entering, and `/` unconditionally points to `<Dashboard />` (the Recruiter Dashboard).
  - *Decision*: 
    1. Create a `RootRedirect` component in `App.jsx` at path `/`: It inspects `localStorage.getItem("token")` and `localStorage.getItem("role")`. If authenticated as `job_seeker`, it immediately redirects to `/candidate-dashboard`. If `recruiter`, it renders `/dashboard`. If `admin`, it renders `/admin`. If unauthenticated, it redirects to `/login`.
    2. In `Login.jsx`, introduce a top tab selector: `[🎓 Job Seeker Login] | [👔 Recruiter Login]`. When "Job Seeker" is selected, the page is branded as "Job Seeker Portal", and on login it verifies the user possesses the `job_seeker` role (preventing recruiters from accidentally logging into candidate view and vice versa).
- **KTD2: Database Engine Strategy — Native MySQL with PyMySQL Driver**
  - *Context*: The report specifies MySQL 8.0 across all chapters and diagrams, but the code currently imports `psycopg`.
  - *Decision*: Replace `psycopg` with `PyMySQL` (`pymysql.connect(host=..., port=..., user=..., password=..., database=...)`). PyMySQL is a pure-Python, zero-C-dependency driver that runs cross-platform without native compiler hurdles. Provide a unified `get_connection()` in `backend/app/database.py` returning standard database connections.
- **KTD3: Query Portability & Last Insert ID Standardization**
  - *Context*: PostgreSQL supports `RETURNING id` directly inside `INSERT INTO ... RETURNING id;`. MySQL does not support `RETURNING id`; it uses `cursor.lastrowid` or `SELECT LAST_INSERT_ID();`.
  - *Decision*: Update `save_candidate`, `save_resume`, `save_evaluation`, `save_skill_gap`, `save_job_recommendation`, `create_job`, and `signup` in `database_service.py`, `jobs.py`, and `auth.py`:
    ```python
    cursor.execute("INSERT INTO table (col) VALUES (%s)", (val,))
    record_id = cursor.lastrowid
    ```
    This is standard MySQL specification and eliminates PostgreSQL syntax errors.
- **KTD4: Aggregate Analytics Portability for MySQL**
  - *Context*: In `dashboard.py` and `admin.py`, queries use PostgreSQL-specific `COUNT(*) FILTER (WHERE decision = 'SHORTLIST')`.
  - *Decision*: Rewrite these to ANSI SQL CASE statements supported by MySQL:
    ```sql
    SELECT
        COUNT(CASE WHEN decision = 'SHORTLIST' THEN 1 END) AS shortlisted,
        COUNT(CASE WHEN decision = 'REVIEW' THEN 1 END) AS review,
        COUNT(CASE WHEN decision = 'REJECT' THEN 1 END) AS rejected,
        AVG(score) AS avg_score
    FROM evaluations;
    ```
    This works universally across MySQL and SQLite.
- **KTD5: Automated MySQL Initialization and Seed Script**
  - *Context*: Developers and evaluation reviewers need to initialize MySQL tables and seed default jobs and users with a single command.
  - *Decision*: Provide `backend/init_mysql.sql` and `backend/app/db/setup_mysql.py` which idempotently creates the database `resume_screening`, runs table creation scripts, and seeds the default job and admin user.

---

## Implementation Units

### U1: Role-Based Portal Routing & Login Redirection Fix
- **Goal**: Ensure Job Seekers see only the Job Seeker website and Recruiters see only the Recruiter website upon login and root navigation.
- **Requirements**: R1
- **Dependencies**: None
- **Files**:
  - `frontend/src/App.jsx`
  - `frontend/src/pages/Login.jsx`
  - `frontend/src/pages/Login.css`
  - `frontend/src/components/Navbar.jsx`
  - `frontend/src/components/ProtectedRoute.jsx`
- **Approach**:
  1. In `frontend/src/pages/Login.jsx`:
     - Add portal mode tabs: `activePortal: "job_seeker" | "recruiter" | "admin"` (defaulting to `"job_seeker"` or `"recruiter"`).
     - Dynamically adapt the left branding panel and heading:
       - If Job Seeker: "Job Seeker Portal", "Access your ATS evaluation, skill gap recommendations, and job matches."
       - If Recruiter: "Recruiter Portal", "Screen resumes, evaluate applicants, and rank candidates with AI."
     - On login submission, verify if `response.data.role` matches the selected portal or allow seamless role redirect with a clear alert if there is a mismatch.
     - Save `token`, `role`, `username`, `user_id` into `localStorage`.
     - Route `job_seeker` to `/candidate-dashboard`, `recruiter` to `/dashboard`, `admin` to `/admin`.
  2. In `frontend/src/App.jsx`:
     - Implement `RootNavigator`:
       ```jsx
       function RootNavigator() {
         const token = localStorage.getItem("token");
         const role = localStorage.getItem("role");
         if (!token) return <Navigate to="/login" replace />;
         if (role === "job_seeker") return <Navigate to="/candidate-dashboard" replace />;
         if (role === "admin") return <Navigate to="/admin" replace />;
         return <Dashboard />;
       }
       ```
     - Map `<Route path="/" element={<RootNavigator />} />`.
     - Map `<Route path="/dashboard" element={<ProtectedRoute allowedRoles={['recruiter', 'admin']}><Dashboard /></ProtectedRoute>} />`.
     - Map `<Route path="/candidate-dashboard" element={<ProtectedRoute allowedRoles={['job_seeker', 'admin']}><CandidateDashboard /></ProtectedRoute>} />`.
  3. In `frontend/src/components/Navbar.jsx`:
     - Brand logo link navigates dynamically based on active role (`role === 'job_seeker' ? '/candidate-dashboard' : role === 'admin' ? '/admin' : '/dashboard'`).
     - Hide Recruiter tabs ("Jobs", "Candidates") completely when role is `job_seeker`.
- **Test Scenarios**:
  - Log in with a candidate account: verify user lands on `/candidate-dashboard` and navbar displays only "My Candidate Portal" and "Upload Resume".
  - Log in with a recruiter account: verify user lands on `/dashboard` with full recruiter tools.
  - Navigate directly to `/`: verify candidate is redirected to `/candidate-dashboard`, recruiter to `/dashboard`.

---

### U2: MySQL Driver & Connection Configuration Backend
- **Goal**: Replace PostgreSQL psycopg connection with PyMySQL driver and configure MySQL environment parameters.
- **Requirements**: R2, R4
- **Dependencies**: None
- **Files**:
  - `backend/requirements.txt`
  - `backend/app/database.py`
  - `backend/.env`
  - `backend/.env.example`
- **Approach**:
  1. Add `pymysql==1.1.1` and `cryptography==43.0.1` to `backend/requirements.txt`.
  2. Update `backend/app/database.py`:
     - Read MySQL environment variables:
       - `MYSQL_HOST = os.getenv("MYSQL_HOST", "localhost")`
       - `MYSQL_PORT = int(os.getenv("MYSQL_PORT", "3306"))`
       - `MYSQL_USER = os.getenv("MYSQL_USER", "root")`
       - `MYSQL_PASSWORD = os.getenv("MYSQL_PASSWORD", "")`
       - `MYSQL_DATABASE = os.getenv("MYSQL_DATABASE", "resume_screening")`
     - Provide `get_connection()`:
       ```python
       import pymysql

       def get_connection():
           return pymysql.connect(
               host=MYSQL_HOST,
               port=MYSQL_PORT,
               user=MYSQL_USER,
               password=MYSQL_PASSWORD,
               database=MYSQL_DATABASE,
               charset="utf8mb4",
               autocommit=False
           )
       ```
  3. Update `backend/.env` and `backend/.env.example` to supply default MySQL credentials.
- **Test Scenarios**:
  - `get_connection()` establishes connection to MySQL, executes `SELECT 1`, and closes cleanly.
  - Correct exception handling and descriptive error messaging when MySQL server is unreachable.

---

### U3: MySQL Schema Initialization & Setup Script
- **Goal**: Author the authoritative MySQL schema and automated database setup script matching Chapter 5.6.
- **Requirements**: R2, R3
- **Dependencies**: U2
- **Files**:
  - `backend/init_mysql.sql`
  - `backend/app/db/setup_mysql.py`
- **Approach**:
  1. Create `backend/init_mysql.sql`:
     - `CREATE DATABASE IF NOT EXISTS resume_screening DEFAULT CHARACTER SET utf8mb4;`
     - `USE resume_screening;`
     - Create 6 tables using MySQL syntax:
       - `users`: `id INT AUTO_INCREMENT PRIMARY KEY`, `username VARCHAR(100) UNIQUE NOT NULL`, `password_hash VARCHAR(255) NOT NULL`, `role VARCHAR(20) NOT NULL DEFAULT 'recruiter'`, `created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP`.
       - `candidates`: `id INT AUTO_INCREMENT PRIMARY KEY`, `user_id INT NULL`, `candidate_code VARCHAR(50) UNIQUE NOT NULL`, `name VARCHAR(100)`, `email VARCHAR(100)`, `phone VARCHAR(50)`, `skills TEXT`, `education TEXT`, `created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP`, `FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE SET NULL`.
       - `resumes`: `id INT AUTO_INCREMENT PRIMARY KEY`, `candidate_id INT`, `filename VARCHAR(255)`, `raw_text LONGTEXT`, `redacted_text LONGTEXT`, `created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP`, `FOREIGN KEY (candidate_id) REFERENCES candidates(id) ON DELETE CASCADE`.
       - `jobs`: `id INT AUTO_INCREMENT PRIMARY KEY`, `user_id INT NULL`, `title VARCHAR(255) NOT NULL`, `description TEXT`, `required_skills TEXT`, `experience VARCHAR(50) DEFAULT '1-3 Years'`, `location VARCHAR(100) DEFAULT 'Remote'`, `created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP`, `FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE SET NULL`.
       - `evaluations`: `id INT AUTO_INCREMENT PRIMARY KEY`, `resume_id INT`, `job_id INT NULL`, `score INT`, `match_percentage DECIMAL(5,2)`, `summary TEXT`, `decision VARCHAR(20)`, `ml_prediction VARCHAR(20)`, `ml_confidence DECIMAL(5,2)`, `created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP`, `FOREIGN KEY (resume_id) REFERENCES resumes(id) ON DELETE CASCADE`, `FOREIGN KEY (job_id) REFERENCES jobs(id) ON DELETE SET NULL`.
       - `job_recommendations`: `id INT AUTO_INCREMENT PRIMARY KEY`, `candidate_id INT`, `job_id INT`, `similarity_score DECIMAL(5,2)`, `created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP`, `FOREIGN KEY (candidate_id) REFERENCES candidates(id) ON DELETE CASCADE`, `FOREIGN KEY (job_id) REFERENCES jobs(id) ON DELETE CASCADE`.
       - `candidate_skill_gaps`: `id INT AUTO_INCREMENT PRIMARY KEY`, `candidate_id INT`, `matched_skills TEXT`, `missing_skills TEXT`, `recommendations TEXT`, `created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP`, `FOREIGN KEY (candidate_id) REFERENCES candidates(id) ON DELETE CASCADE`.
     - Seed default job (`id = 1`) using `INSERT IGNORE INTO jobs ...`.
  2. Implement `backend/app/db/setup_mysql.py`:
     - Reads connection settings, connects to MySQL server without database first, creates `resume_screening`, runs `init_mysql.sql`, and creates default admin user (`admin` / `admin`).
- **Test Scenarios**:
  - Run `python backend/app/db/setup_mysql.py`: All 7 tables created with foreign keys, default job inserted, idempotent on multiple executions.

---

### U4: Query Refactoring for MySQL Compatibility
- **Goal**: Adapt all queries across backend services and routes to eliminate PostgreSQL-specific syntax.
- **Requirements**: R3
- **Dependencies**: U2, U3
- **Files**:
  - `backend/app/services/database_service.py`
  - `backend/app/routes/auth.py`
  - `backend/app/routes/jobs.py`
  - `backend/app/routes/admin.py`
  - `backend/app/routes/dashboard.py`
- **Approach**:
  1. In `database_service.py`:
     - Update `save_candidate`: Remove `RETURNING id`, execute insert, retrieve ID with `cursor.lastrowid`.
     - Update `save_resume`: Remove `RETURNING id`, retrieve ID with `cursor.lastrowid`.
     - Update `save_evaluation`: Remove `RETURNING id`, retrieve ID with `cursor.lastrowid`.
     - Update `save_skill_gap`: Remove `RETURNING id`, retrieve ID with `cursor.lastrowid`.
     - Update `save_job_recommendation`: Remove `RETURNING id`, retrieve ID with `cursor.lastrowid`.
  2. In `backend/app/routes/auth.py`:
     - In `signup`: Replace `RETURNING id` with `cursor.lastrowid`.
  3. In `backend/app/routes/jobs.py`:
     - In `create_job`: Replace `RETURNING id` with `cursor.lastrowid`.
  4. In `backend/app/routes/dashboard.py` & `backend/app/routes/admin.py`:
     - Replace `COUNT(*) FILTER (WHERE decision = 'SHORTLIST')` with `COUNT(CASE WHEN decision = 'SHORTLIST' THEN 1 END)`.
     - Replace `COUNT(*) FILTER (WHERE decision = 'REVIEW')` with `COUNT(CASE WHEN decision = 'REVIEW' THEN 1 END)`.
     - Replace `COUNT(*) FILTER (WHERE decision = 'REJECT')` with `COUNT(CASE WHEN decision = 'REJECT' THEN 1 END)`.
- **Test Scenarios**:
  - Insert user, candidate, resume, and evaluation into MySQL and verify returned IDs match `cursor.lastrowid`.
  - Fetch dashboard stats: verify counts for Shortlist, Review, and Reject calculate accurately without SQL syntax errors.

---

### U5: Docker Compose MySQL 8.0 Environment
- **Goal**: Update Docker Compose configuration to spin up MySQL 8.0 with pre-configured schemas.
- **Requirements**: R2, R4
- **Dependencies**: U3
- **Files**:
  - `docker-compose.yml`
  - `docker-compose.prod.yml`
- **Approach**:
  1. In `docker-compose.yml`:
     - Change service `db` to image `mysql:8.0`.
     - Set environment:
       - `MYSQL_DATABASE: resume_screening`
       - `MYSQL_ROOT_PASSWORD: password`
       - `MYSQL_USER: ujwal`
       - `MYSQL_PASSWORD: password`
     - Map port `"3306:3306"`.
     - Mount `./backend/init_mysql.sql:/docker-entrypoint-initdb.d/init.sql`.
     - Update backend environment `DATABASE_URL` / MySQL parameters to point to `db:3306`.
- **Test Scenarios**:
  - Syntax check of `docker-compose.yml` validates clean service definitions.

---

### U6: End-to-End Verification & Automated Testing
- **Goal**: Author comprehensive tests verifying MySQL query compatibility and portal separation.
- **Requirements**: R1, R2, R3, R4
- **Dependencies**: U1, U2, U3, U4, U5
- **Files**:
  - `backend/tests/test_mysql_and_portals.py`
  - `backend/tests/test_report_features.py`
  - `backend/tests/test_pipeline_unit.py`
- **Approach**:
  1. Create `backend/tests/test_mysql_and_portals.py`:
     - Test 1: Validate MySQL query generation and `lastrowid` logic.
     - Test 2: Validate aggregate CASE expressions.
     - Test 3: Validate role authentication claims and token decoding for `job_seeker` vs `recruiter`.
     - Test 4: Validate route permissions (`require_roles`).
  2. Run full pytest/unittest suite across all test modules.
  3. Run `npm run build` on the frontend.
- **Test Scenarios**:
  - 100% of automated tests pass.
  - Frontend production build succeeds with 0 errors.

---

## Verification Contract

### Automated Test Plan
- Run `PYTHONPATH=backend ./backend/venv/bin/python3 -m unittest discover -s backend/tests -p "test_*.py"`
  - Verifies DOCX/PDF parser, NLTK tokenization, Cross-Encoder reranking, PII redaction, SBERT similarity, MySQL query helpers, and RBAC tokens.
- Run `npm --prefix frontend run build`
  - Verifies clean compilation of all React components (`Login.jsx`, `CandidateDashboard.jsx`, `Dashboard.jsx`, `AdminDashboard.jsx`, `Navbar.jsx`).

### Manual End-to-End Walkthrough
1. **Job Seeker Portal Redirection**:
   - Navigate to `/login`.
   - Select **"🎓 Job Seeker Portal"**.
   - Enter candidate credentials and click Sign In.
   - Verify immediate redirect to `/candidate-dashboard`.
   - Verify the top navigation displays only candidate options (`My Candidate Portal`, `Upload Resume`) with a green `JOB SEEKER` badge.
   - Enter `http://localhost:5173/` in the URL bar: verify it redirects directly back to `/candidate-dashboard`, NEVER showing the recruiter dashboard.
2. **Recruiter Portal Redirection**:
   - Log out, navigate to `/login`, and select **"👔 Recruiter Portal"**.
   - Enter recruiter credentials and sign in.
   - Verify immediate redirect to `/dashboard`.
   - Verify recruiter navigation tabs (`Dashboard`, `Jobs`, `Upload Resume`, `Candidates`) are displayed.
3. **MySQL Database Operations**:
   - Run `python backend/app/db/setup_mysql.py` to initialize MySQL tables.
   - Upload a test `.docx` or `.pdf` resume.
   - Verify records are created in MySQL tables: `resumes`, `evaluations`, `job_recommendations`.
   - Check `/admin/stats` and verify decision counts (`shortlisted`, `review`, `rejected`) calculate via MySQL `COUNT(CASE...)`.

---

## Definition of Done

- [ ] Job Seekers logging in or visiting `/` are strictly directed to `/candidate-dashboard` and never see the recruiter website.
- [ ] Recruiters logging in or visiting `/` are directed to the Recruiter dashboard.
- [ ] Login screen provides clear portal selection between Job Seeker and Recruiter.
- [ ] MySQL 8.0 is established as the primary database with `PyMySQL` driver.
- [ ] `init_mysql.sql` and `setup_mysql.py` are created and fully functional for MySQL 8.0.
- [ ] All `RETURNING id` and PostgreSQL `FILTER` queries are converted to MySQL `cursor.lastrowid` and `COUNT(CASE ...)`.
- [ ] `docker-compose.yml` specifies `mysql:8.0` on port 3306.
- [ ] All automated tests pass cleanly and Vite frontend builds without error.
