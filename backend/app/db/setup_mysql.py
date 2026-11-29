import os
import pymysql
import bcrypt
from dotenv import load_dotenv

load_dotenv()

MYSQL_HOST = os.getenv("MYSQL_HOST", "localhost")
MYSQL_PORT = int(os.getenv("MYSQL_PORT", "3306"))
MYSQL_USER = os.getenv("MYSQL_USER", "root")
MYSQL_PASSWORD = os.getenv("MYSQL_PASSWORD", "password")
MYSQL_DATABASE = os.getenv("MYSQL_DATABASE", "resume_screening")

ADMIN_USERNAME = os.getenv("ADMIN_USERNAME", "admin")
ADMIN_PASSWORD = os.getenv("ADMIN_PASSWORD", "admin")

TABLE_DDLS = [
    """
    CREATE TABLE IF NOT EXISTS users (
        id INT AUTO_INCREMENT PRIMARY KEY,
        username VARCHAR(255) NOT NULL UNIQUE,
        password_hash VARCHAR(255) NOT NULL,
        role VARCHAR(50) NOT NULL DEFAULT 'recruiter',
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
    """,
    """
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
    """,
    """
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
    """,
    """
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
    """,
    """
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
    """,
    """
    CREATE TABLE IF NOT EXISTS job_recommendations (
        id INT AUTO_INCREMENT PRIMARY KEY,
        candidate_id INT NOT NULL,
        job_id INT NOT NULL,
        similarity_score DECIMAL(5,2),
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        CONSTRAINT fk_job_recs_candidate FOREIGN KEY (candidate_id) REFERENCES candidates(id) ON DELETE CASCADE,
        CONSTRAINT fk_job_recs_job FOREIGN KEY (job_id) REFERENCES jobs(id) ON DELETE CASCADE
    ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
    """,
    """
    CREATE TABLE IF NOT EXISTS candidate_skill_gaps (
        id INT AUTO_INCREMENT PRIMARY KEY,
        candidate_id INT NOT NULL UNIQUE,
        matched_skills LONGTEXT,
        missing_skills LONGTEXT,
        recommendations LONGTEXT,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        CONSTRAINT fk_skill_gaps_candidate FOREIGN KEY (candidate_id) REFERENCES candidates(id) ON DELETE CASCADE
    ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
    """
]

def init_mysql_database():
    print(f"Connecting to MySQL server at {MYSQL_HOST}:{MYSQL_PORT}...")
    server_conn = pymysql.connect(
        host=MYSQL_HOST,
        port=MYSQL_PORT,
        user=MYSQL_USER,
        password=MYSQL_PASSWORD,
        charset="utf8mb4",
        autocommit=True
    )

    try:
        with server_conn.cursor() as cursor:
            cursor.execute(
                f"CREATE DATABASE IF NOT EXISTS `{MYSQL_DATABASE}` "
                "CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;"
            )
            print(f"Database `{MYSQL_DATABASE}` verified.")
    finally:
        server_conn.close()

    db_conn = pymysql.connect(
        host=MYSQL_HOST,
        port=MYSQL_PORT,
        user=MYSQL_USER,
        password=MYSQL_PASSWORD,
        database=MYSQL_DATABASE,
        charset="utf8mb4",
        autocommit=False
    )

    try:
        with db_conn.cursor() as cursor:
            for ddl in TABLE_DDLS:
                cursor.execute(ddl)

            # Seed admin user if not exists
            cursor.execute("SELECT id FROM users WHERE username = %s", (ADMIN_USERNAME,))
            if not cursor.fetchone():
                admin_hash = bcrypt.hashpw(ADMIN_PASSWORD.encode("utf-8"), bcrypt.gensalt()).decode("utf-8")
                cursor.execute(
                    "INSERT INTO users (username, password_hash, role) VALUES (%s, %s, %s)",
                    (ADMIN_USERNAME, admin_hash, "admin")
                )
                print(f"Admin user '{ADMIN_USERNAME}' created.")

            # Seed default job if empty
            cursor.execute("SELECT id FROM jobs LIMIT 1")
            if not cursor.fetchone():
                cursor.execute(
                    """
                    INSERT INTO jobs (title, department, location, experience, description, requirements)
                    VALUES (%s, %s, %s, %s, %s, %s)
                    """,
                    (
                        "Python Developer",
                        "Engineering",
                        "Bangalore, India (Hybrid)",
                        "2-4 Years",
                        "We are seeking a talented Python Developer to join our core AI and backend engineering team. Responsibilities include building scalable REST APIs, integrating ML models, and designing database architectures.",
                        "Python, FastAPI, MySQL, Docker, Machine Learning, Git, PyTorch or Scikit-learn"
                    )
                )
                print("Default job seeded.")

        db_conn.commit()
        print("MySQL schema initialization completed successfully!")
    finally:
        db_conn.close()

if __name__ == "__main__":
    init_mysql_database()
