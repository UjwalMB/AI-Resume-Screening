-- ====================================================================
-- AI Resume Screening & Candidate Recommendation Platform
-- MySQL 8.0 Database Initialization DDL (Chapter 5.6 Schema)
-- ====================================================================

CREATE DATABASE IF NOT EXISTS resume_screening
  CHARACTER SET utf8mb4
  COLLATE utf8mb4_unicode_ci;

USE resume_screening;

-- --------------------------------------------------------------------
-- 1. USERS TABLE
-- --------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS users (
    id INT AUTO_INCREMENT PRIMARY KEY,
    username VARCHAR(255) NOT NULL UNIQUE,
    password_hash VARCHAR(255) NOT NULL,
    role VARCHAR(50) NOT NULL DEFAULT 'recruiter',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- --------------------------------------------------------------------
-- 2. JOBS TABLE
-- --------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS jobs (
    id INT AUTO_INCREMENT PRIMARY KEY,
    user_id INT NULL,
    title VARCHAR(255) NOT NULL,
    department VARCHAR(255),
    location VARCHAR(255) DEFAULT 'Remote',
    experience VARCHAR(100) DEFAULT '1-3 Years',
    description LONGTEXT,
    required_skills LONGTEXT,
    requirements LONGTEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT fk_jobs_user FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE SET NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- --------------------------------------------------------------------
-- 3. CANDIDATES TABLE
-- --------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS candidates (
    id INT AUTO_INCREMENT PRIMARY KEY,
    user_id INT NULL UNIQUE,
    candidate_code VARCHAR(100) NOT NULL UNIQUE,
    name VARCHAR(255),
    email VARCHAR(255),
    phone VARCHAR(100),
    skills LONGTEXT,
    education LONGTEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT fk_candidates_user FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE SET NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- --------------------------------------------------------------------
-- 4. RESUMES TABLE
-- --------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS resumes (
    id INT AUTO_INCREMENT PRIMARY KEY,
    candidate_id INT NOT NULL,
    filename VARCHAR(255),
    file_path VARCHAR(500),
    status VARCHAR(50) DEFAULT 'processed',
    raw_text LONGTEXT,
    redacted_text LONGTEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT fk_resumes_candidate FOREIGN KEY (candidate_id) REFERENCES candidates(id) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- --------------------------------------------------------------------
-- 5. EVALUATIONS TABLE
-- --------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS evaluations (
    id INT AUTO_INCREMENT PRIMARY KEY,
    candidate_id INT NOT NULL,
    job_id INT NOT NULL,
    score DECIMAL(5,2),
    match_percentage DECIMAL(5,2),
    decision VARCHAR(50),
    summary LONGTEXT,
    ml_prediction VARCHAR(100),
    ml_confidence DECIMAL(5,2),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT fk_evaluations_candidate FOREIGN KEY (candidate_id) REFERENCES candidates(id) ON DELETE CASCADE,
    CONSTRAINT fk_evaluations_job FOREIGN KEY (job_id) REFERENCES jobs(id) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- --------------------------------------------------------------------
-- 6. JOB_RECOMMENDATIONS TABLE
-- --------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS job_recommendations (
    id INT AUTO_INCREMENT PRIMARY KEY,
    candidate_id INT NOT NULL,
    job_id INT NOT NULL,
    similarity_score DECIMAL(5,2),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT fk_job_recs_candidate FOREIGN KEY (candidate_id) REFERENCES candidates(id) ON DELETE CASCADE,
    CONSTRAINT fk_job_recs_job FOREIGN KEY (job_id) REFERENCES jobs(id) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- --------------------------------------------------------------------
-- 7. CANDIDATE_SKILL_GAPS TABLE
-- --------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS candidate_skill_gaps (
    id INT AUTO_INCREMENT PRIMARY KEY,
    candidate_id INT NOT NULL UNIQUE,
    matched_skills LONGTEXT,
    missing_skills LONGTEXT,
    recommendations LONGTEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT fk_skill_gaps_candidate FOREIGN KEY (candidate_id) REFERENCES candidates(id) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- --------------------------------------------------------------------
-- DEFAULT JOB SEEDING
-- --------------------------------------------------------------------
INSERT INTO jobs (title, department, location, experience, description, required_skills, requirements)
SELECT 'Python Developer', 'Engineering', 'Bangalore, India (Hybrid)', '2-4 Years',
       'We are seeking a talented Python Developer to join our core AI and backend engineering team. Responsibilities include building scalable REST APIs, integrating ML models, and designing database architectures.',
       'Python, FastAPI, MySQL, Docker, Machine Learning, Git, PyTorch or Scikit-learn',
       'Python, FastAPI, MySQL, Docker, Machine Learning, Git, PyTorch or Scikit-learn'
FROM DUAL
WHERE NOT EXISTS (SELECT 1 FROM jobs WHERE title = 'Python Developer');
