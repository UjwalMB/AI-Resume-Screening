from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from typing import Optional

from app.database import get_connection
from app.auth import (
    require_roles,
    ROLE_ADMIN,
    VALID_ROLES
)


# =========================================================
# ROUTER
# =========================================================

router = APIRouter(
    prefix="/admin",
    tags=["Administration"],
    dependencies=[Depends(require_roles([ROLE_ADMIN]))]
)


# =========================================================
# REQUEST MODELS
# =========================================================

class UpdateRoleRequest(BaseModel):
    role: str


# =========================================================
# GET ALL USERS
# =========================================================

@router.get("/users")
def get_all_users():
    """
    List all registered users with their roles and linked profile summaries.
    """
    connection = get_connection()
    try:
        with connection.cursor() as cursor:
            cursor.execute(
                """
                SELECT
                    u.id,
                    u.username,
                    u.role,
                    u.created_at,
                    c.candidate_code,
                    (SELECT COUNT(*) FROM jobs j WHERE j.user_id = u.id) AS job_count
                FROM users u
                LEFT JOIN candidates c ON u.id = c.user_id
                ORDER BY u.id ASC;
                """
            )
            rows = cursor.fetchall()
            users = []
            for r in rows:
                users.append({
                    "id": r[0],
                    "username": r[1],
                    "role": r[2],
                    "created_at": str(r[3]) if r[3] else None,
                    "candidate_code": r[4],
                    "job_count": r[5] or 0
                })
            return users
    finally:
        connection.close()


# =========================================================
# UPDATE USER ROLE
# =========================================================

@router.put("/users/{user_id}/role")
def update_user_role(user_id: int, request: UpdateRoleRequest):
    """
    Change a user's role (job_seeker, recruiter, admin).
    """
    target_role = request.role.strip().lower()
    if target_role not in VALID_ROLES:
        raise HTTPException(
            status_code=400,
            detail=f"Invalid role '{target_role}'. Valid roles: {', '.join(sorted(VALID_ROLES))}"
        )

    connection = get_connection()
    try:
        with connection.cursor() as cursor:
            cursor.execute("SELECT id, username FROM users WHERE id = %s", (user_id,))
            user = cursor.fetchone()
            if not user:
                raise HTTPException(status_code=404, detail="User not found")

            cursor.execute(
                """
                UPDATE users
                SET role = %s
                WHERE id = %s
                """,
                (target_role, user_id)
            )
            username = user[1]

        connection.commit()
        return {
            "message": "User role updated successfully",
            "user_id": user_id,
            "username": username,
            "role": target_role
        }
    finally:
        connection.close()


# =========================================================
# DELETE USER
# =========================================================

@router.delete("/users/{user_id}")
def delete_user(user_id: int):
    """
    Delete a user account.
    """
    connection = get_connection()
    try:
        with connection.cursor() as cursor:
            cursor.execute(
                """
                DELETE FROM users
                WHERE id = %s
                """,
                (user_id,)
            )
            if cursor.rowcount == 0:
                raise HTTPException(status_code=404, detail="User not found")

        connection.commit()
        return {
            "message": "User deleted successfully",
            "user_id": user_id
        }
    finally:
        connection.close()


# =========================================================
# SYSTEM OVERVIEW STATS (Admin Portal)
# =========================================================

@router.get("/stats")
def get_system_stats():
    """
    System-wide overview for the Administrator portal:
    Total users by role, total resumes, jobs, and evaluation outcomes.
    """
    connection = get_connection()
    try:
        with connection.cursor() as cursor:
            # Users by role
            cursor.execute(
                """
                SELECT role, COUNT(*)
                FROM users
                GROUP BY role;
                """
            )
            role_counts = {r[0]: r[1] for r in cursor.fetchall()}

            # Total counts
            cursor.execute("SELECT COUNT(*) FROM users;")
            total_users = cursor.fetchone()[0]

            cursor.execute("SELECT COUNT(*) FROM jobs;")
            total_jobs = cursor.fetchone()[0]

            cursor.execute("SELECT COUNT(*) FROM resumes;")
            total_resumes = cursor.fetchone()[0]

            cursor.execute("SELECT COUNT(*) FROM candidates;")
            total_candidates = cursor.fetchone()[0]

            # Evaluations breakdown
            cursor.execute(
                """
                SELECT
                    COUNT(CASE WHEN decision = 'SHORTLIST' THEN 1 END) AS shortlisted,
                    COUNT(CASE WHEN decision = 'REVIEW' THEN 1 END) AS review,
                    COUNT(CASE WHEN decision = 'REJECT' THEN 1 END) AS rejected,
                    AVG(score) AS avg_score
                FROM evaluations;
                """
            )
            eval_row = cursor.fetchone()
            shortlisted = eval_row[0] or 0
            review = eval_row[1] or 0
            rejected = eval_row[2] or 0
            avg_score = round(float(eval_row[3]), 2) if eval_row[3] is not None else 0.0

            return {
                "total_users": total_users,
                "users_by_role": {
                    "job_seeker": role_counts.get("job_seeker", 0),
                    "recruiter": role_counts.get("recruiter", 0),
                    "admin": role_counts.get("admin", 0)
                },
                "total_jobs": total_jobs,
                "total_resumes": total_resumes,
                "total_candidates": total_candidates,
                "evaluations": {
                    "shortlisted": shortlisted,
                    "review": review,
                    "rejected": rejected,
                    "average_score": avg_score
                }
            }
    finally:
        connection.close()
