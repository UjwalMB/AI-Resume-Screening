import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

from app.database import get_connection


def run_migration():
    """
    Apply database schema initialization and migrations to align with Chapter 5.6 of the project report.
    """
    connection = get_connection()
    try:
        with connection.cursor() as cursor:
            # 1. Base table creation (IF NOT EXISTS)
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS users (
                    id              SERIAL PRIMARY KEY,
                    username        VARCHAR(100) UNIQUE NOT NULL,
                    password_hash   VARCHAR(255) NOT NULL,
                    created_at      TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                );

                CREATE TABLE IF NOT EXISTS candidates (
                    id              SERIAL PRIMARY KEY,
                    candidate_code  VARCHAR(50) UNIQUE NOT NULL,
                    created_at      TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                );

                CREATE TABLE IF NOT EXISTS resumes (
                    id              SERIAL PRIMARY KEY,
                    candidate_id    INTEGER REFERENCES candidates(id) ON DELETE CASCADE,
                    filename        VARCHAR(255),
                    raw_text        TEXT,
                    redacted_text   TEXT,
                    created_at      TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                );

                CREATE TABLE IF NOT EXISTS jobs (
                    id              SERIAL PRIMARY KEY,
                    title           VARCHAR(255) NOT NULL,
                    description     TEXT,
                    required_skills TEXT,
                    created_at      TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                );

                CREATE TABLE IF NOT EXISTS evaluations (
                    id                  SERIAL PRIMARY KEY,
                    resume_id           INTEGER REFERENCES resumes(id) ON DELETE CASCADE,
                    job_id              INTEGER REFERENCES jobs(id) ON DELETE SET NULL,
                    score               INTEGER,
                    match_percentage    DECIMAL(5, 2),
                    summary             TEXT,
                    decision            VARCHAR(20),
                    ml_prediction       VARCHAR(20),
                    ml_confidence       DECIMAL(5, 2),
                    created_at          TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                );

                CREATE TABLE IF NOT EXISTS candidate_skill_gaps (
                    id              SERIAL PRIMARY KEY,
                    candidate_id    INTEGER REFERENCES candidates(id) ON DELETE CASCADE,
                    matched_skills  TEXT,
                    missing_skills  TEXT,
                    recommendations TEXT,
                    created_at      TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                );
            """)

            # 2. Add columns if missing (backward-compatible upgrade)
            # users table
            cursor.execute("""
                ALTER TABLE users
                ADD COLUMN IF NOT EXISTS role VARCHAR(20) NOT NULL DEFAULT 'recruiter';
            """)

            # jobs table
            cursor.execute("""
                ALTER TABLE jobs
                ADD COLUMN IF NOT EXISTS user_id INTEGER REFERENCES users(id) ON DELETE SET NULL;
            """)
            cursor.execute("""
                ALTER TABLE jobs
                ADD COLUMN IF NOT EXISTS experience VARCHAR(50) DEFAULT '1-3 Years';
            """)
            cursor.execute("""
                ALTER TABLE jobs
                ADD COLUMN IF NOT EXISTS location VARCHAR(100) DEFAULT 'Remote';
            """)

            # candidates table
            cursor.execute("""
                ALTER TABLE candidates
                ADD COLUMN IF NOT EXISTS user_id INTEGER REFERENCES users(id) ON DELETE SET NULL;
            """)
            cursor.execute("""
                ALTER TABLE candidates
                ADD COLUMN IF NOT EXISTS name VARCHAR(100);
            """)
            cursor.execute("""
                ALTER TABLE candidates
                ADD COLUMN IF NOT EXISTS email VARCHAR(100);
            """)
            cursor.execute("""
                ALTER TABLE candidates
                ADD COLUMN IF NOT EXISTS phone VARCHAR(50);
            """)
            cursor.execute("""
                ALTER TABLE candidates
                ADD COLUMN IF NOT EXISTS skills TEXT;
            """)
            cursor.execute("""
                ALTER TABLE candidates
                ADD COLUMN IF NOT EXISTS education TEXT;
            """)

            # job_recommendations table
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS job_recommendations (
                    id                  SERIAL PRIMARY KEY,
                    candidate_id        INTEGER REFERENCES candidates(id) ON DELETE CASCADE,
                    job_id              INTEGER REFERENCES jobs(id) ON DELETE CASCADE,
                    similarity_score    DECIMAL(5, 2),
                    created_at          TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                );
            """)

            # Default job
            cursor.execute("""
                INSERT INTO jobs (title, description, required_skills, experience, location)
                SELECT 'General Software Developer',
                       'General software development position',
                       'Python, JavaScript, SQL, Git',
                       '1-3 Years',
                       'Remote'
                WHERE NOT EXISTS (SELECT 1 FROM jobs WHERE id = 1);
            """)

            # Update default admin user role if user exists
            cursor.execute("""
                UPDATE users SET role = 'admin' WHERE username = 'admin' AND role != 'admin';
            """)

        connection.commit()
        print("Schema initialization and migration completed successfully.")
    finally:
        connection.close()


if __name__ == "__main__":
    run_migration()
