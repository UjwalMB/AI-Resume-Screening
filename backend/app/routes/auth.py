from fastapi import APIRouter, HTTPException, Depends
from pydantic import BaseModel
from typing import Optional

import bcrypt

from app.auth import (
    ADMIN_USERNAME,
    ADMIN_PASSWORD,
    AUTH_TOKEN,
    ROLE_JOB_SEEKER,
    ROLE_RECRUITER,
    ROLE_ADMIN,
    VALID_ROLES,
    generate_user_token,
    get_current_user
)

from app.database import get_connection


# =========================================================
# ROUTER
# =========================================================

router = APIRouter(
    prefix="/auth",
    tags=["Authentication"]
)


# =========================================================
# REQUEST MODELS
# =========================================================

class LoginRequest(BaseModel):
    username: str
    password: str


class SignupRequest(BaseModel):
    username: str
    password: str
    role: Optional[str] = "recruiter"


# =========================================================
# SIGNUP
# =========================================================

@router.post("/signup")
def signup(request: SignupRequest):
    # -----------------------------------------------------
    # VALIDATE INPUT
    # -----------------------------------------------------

    username = request.username.strip()
    if not username:
        raise HTTPException(
            status_code=400,
            detail="Username is required"
        )

    if len(request.password) < 4:
        raise HTTPException(
            status_code=400,
            detail="Password must be at least 4 characters"
        )

    role = (request.role or "recruiter").strip().lower()
    if role not in VALID_ROLES:
        raise HTTPException(
            status_code=400,
            detail=f"Invalid role '{role}'. Allowed roles: {', '.join(sorted(VALID_ROLES))}"
        )

    # -----------------------------------------------------
    # CHECK IF USERNAME ALREADY EXISTS
    # -----------------------------------------------------

    connection = get_connection()

    try:
        with connection.cursor() as cursor:
            cursor.execute(
                """
                SELECT id FROM users
                WHERE username = %s
                """,
                (username,)
            )

            existing_user = cursor.fetchone()

            if existing_user:
                raise HTTPException(
                    status_code=409,
                    detail="Username already exists"
                )

            # -------------------------------------------------
            # HASH PASSWORD
            # -------------------------------------------------

            password_hash = bcrypt.hashpw(
                request.password.encode("utf-8"),
                bcrypt.gensalt()
            ).decode("utf-8")

            # -------------------------------------------------
            # INSERT USER
            # -------------------------------------------------

            cursor.execute(
                """
                INSERT INTO users (
                    username,
                    password_hash,
                    role
                )
                VALUES (%s, %s, %s)
                RETURNING id
                """,
                (
                    username,
                    password_hash,
                    role
                )
            )

            user_id = cursor.fetchone()[0]

            # If signing up as a job_seeker, also create or link candidate record
            if role == ROLE_JOB_SEEKER:
                candidate_code = f"CAND-{user_id:04d}"
                cursor.execute(
                    """
                    INSERT INTO candidates (user_id, candidate_code, name)
                    VALUES (%s, %s, %s)
                    ON CONFLICT (candidate_code) DO NOTHING
                    """,
                    (user_id, candidate_code, username)
                )

        connection.commit()

        token = generate_user_token(user_id, username, role)

        return {
            "authenticated": True,
            "username": username,
            "role": role,
            "user_id": user_id,
            "token": token
        }

    finally:
        connection.close()


# =========================================================
# LOGIN
# =========================================================

@router.post("/login")
def login(request: LoginRequest):
    # -----------------------------------------------------
    # CHECK ADMIN CREDENTIALS (env-based fallback)
    # -----------------------------------------------------

    if (
        request.username == ADMIN_USERNAME
        and request.password == ADMIN_PASSWORD
    ):
        token = generate_user_token(1, ADMIN_USERNAME, ROLE_ADMIN)
        return {
            "authenticated": True,
            "username": ADMIN_USERNAME,
            "role": ROLE_ADMIN,
            "user_id": 1,
            "token": token
        }

    # -----------------------------------------------------
    # CHECK DATABASE USERS
    # -----------------------------------------------------

    connection = get_connection()

    try:
        with connection.cursor() as cursor:
            cursor.execute(
                """
                SELECT id, username, password_hash, role
                FROM users
                WHERE username = %s
                """,
                (request.username,)
            )

            user = cursor.fetchone()

        if not user:
            raise HTTPException(
                status_code=401,
                detail="Invalid username or password"
            )

        password_valid = bcrypt.checkpw(
            request.password.encode("utf-8"),
            user[2].encode("utf-8")
        )

        if not password_valid:
            raise HTTPException(
                status_code=401,
                detail="Invalid username or password"
            )

        user_id = user[0]
        username = user[1]
        role = user[3] if len(user) > 3 and user[3] else ROLE_RECRUITER

        token = generate_user_token(user_id, username, role)

        return {
            "authenticated": True,
            "username": username,
            "role": role,
            "user_id": user_id,
            "token": token
        }

    finally:
        connection.close()


# =========================================================
# CURRENT USER INFO
# =========================================================

@router.get("/me")
def me(current_user: dict = Depends(get_current_user)):
    return {
        "authenticated": True,
        "user_id": current_user.get("user_id"),
        "username": current_user.get("username"),
        "role": current_user.get("role")
    }
