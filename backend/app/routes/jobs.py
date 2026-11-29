from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from typing import Optional

from app.database import get_connection, is_postgres
from app.auth import get_current_user, require_roles, ROLE_RECRUITER, ROLE_ADMIN, require_authentication


router = APIRouter(
    prefix="/jobs",
    tags=["Jobs"]
)


# =========================================================
# REQUEST MODEL
# =========================================================

class JobCreate(BaseModel):
    title: str
    description: str
    required_skills: str
    experience: Optional[str] = "1-3 Years"
    location: Optional[str] = "Remote"


# =========================================================
# GET ALL JOBS
# =========================================================

@router.get("")
def get_jobs(
    authenticated: bool = Depends(require_authentication)
):
    connection = get_connection()
    cursor = connection.cursor()

    try:
        cursor.execute(
            """
            SELECT
                id,
                title,
                description,
                required_skills,
                COALESCE(experience, '1-3 Years'),
                COALESCE(location, 'Remote'),
                user_id,
                created_at
            FROM jobs
            ORDER BY id DESC;
            """
        )

        rows = cursor.fetchall()
        jobs = []

        for row in rows:
            jobs.append({
                "id": row[0],
                "title": row[1],
                "description": row[2],
                "required_skills": row[3],
                "experience": row[4],
                "location": row[5],
                "user_id": row[6],
                "created_at": str(row[7]) if row[7] else None
            })

        return jobs

    finally:
        cursor.close()
        connection.close()


# =========================================================
# GET SINGLE JOB
# =========================================================

@router.get("/{job_id}")
def get_job(
    job_id: int,
    authenticated: bool = Depends(require_authentication)
):
    connection = get_connection()
    cursor = connection.cursor()

    try:
        cursor.execute(
            """
            SELECT
                id,
                title,
                description,
                required_skills,
                COALESCE(experience, '1-3 Years'),
                COALESCE(location, 'Remote'),
                user_id,
                created_at
            FROM jobs
            WHERE id = %s;
            """,
            (job_id,)
        )

        row = cursor.fetchone()
        if not row:
            raise HTTPException(status_code=404, detail="Job not found")

        return {
            "id": row[0],
            "title": row[1],
            "description": row[2],
            "required_skills": row[3],
            "experience": row[4],
            "location": row[5],
            "user_id": row[6],
            "created_at": str(row[7]) if row[7] else None
        }

    finally:
        cursor.close()
        connection.close()


# =========================================================
# CREATE JOB
# =========================================================

@router.post("/create")
def create_job(
    job: JobCreate,
    current_user: dict = Depends(get_current_user)
):
    connection = get_connection()
    cursor = connection.cursor()

    try:
        if is_postgres(connection):
            cursor.execute(
                """
                INSERT INTO jobs (
                    title,
                    description,
                    required_skills,
                    experience,
                    location,
                    user_id
                )
                VALUES (%s, %s, %s, %s, %s, %s)
                """,
                (
                    job.title.strip(),
                    job.description.strip(),
                    job.required_skills.strip(),
                    (job.experience or "1-3 Years").strip(),
                    (job.location or "Remote").strip(),
                    current_user.get("user_id")
                )
            )
            cursor.execute("SELECT lastval();")
            job_id = cursor.fetchone()[0]
        else:
            cursor.execute(
                """
                INSERT INTO jobs (
                    title,
                    description,
                    required_skills,
                    requirements,
                    experience,
                    location,
                    user_id
                )
                VALUES (%s, %s, %s, %s, %s, %s, %s)
                """,
                (
                    job.title.strip(),
                    job.description.strip(),
                    job.required_skills.strip(),
                    job.required_skills.strip(),
                    (job.experience or "1-3 Years").strip(),
                    (job.location or "Remote").strip(),
                    current_user.get("user_id")
                )
            )
            job_id = cursor.lastrowid
        connection.commit()

        return {
            "message": "Job created successfully",
            "job_id": job_id
        }

    finally:
        cursor.close()
        connection.close()
