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
    decode_user_token,
    get_current_user,
    normalize_role
)

from app.database import get_connection, is_postgres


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

    role = normalize_role(request.role)
    if not role:
        raise HTTPException(
            status_code=400,
            detail=f"Invalid role '{request.role}'. Valid roles are: 'recruiter', 'job_seeker'"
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
                """,
                (
                    username,
                    password_hash,
                    role
                )
            )

            if is_postgres(connection):
                cursor.execute("SELECT id FROM users WHERE username = %s", (username,))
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
            else:
                user_id = cursor.lastrowid

                # If signing up as a job_seeker, also create or link candidate record
                if role == ROLE_JOB_SEEKER:
                    candidate_code = f"CAND-{user_id:04d}"
                    cursor.execute(
                        """
                        INSERT IGNORE INTO candidates (user_id, candidate_code, name)
                        VALUES (%s, %s, %s)
                        """,
                        (user_id, candidate_code, username)
                    )

        connection.commit()

        token = generate_user_token(user_id, username, role)

        user_data = {
            "id": user_id,
            "user_id": user_id,
            "username": username,
            "name": username,
            "role": role
        }

        return {
            "authenticated": True,
            "user": user_data,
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
        admin_data = {
            "id": 1,
            "user_id": 1,
            "username": ADMIN_USERNAME,
            "name": ADMIN_USERNAME,
            "role": ROLE_ADMIN
        }
        return {
            "authenticated": True,
            "user": admin_data,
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
        raw_role = user[3] if len(user) > 3 and user[3] else None
        role = normalize_role(raw_role)

        if not role:
            raise HTTPException(
                status_code=403,
                detail="User account does not have a recognized role. Please contact administrator."
            )

        token = generate_user_token(user_id, username, role)

        user_data = {
            "id": user_id,
            "user_id": user_id,
            "username": username,
            "name": username,
            "role": role
        }

        return {
            "authenticated": True,
            "user": user_data,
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
    user_id = current_user.get("user_id")
    username = current_user.get("username")
    role = normalize_role(current_user.get("role"))

    # Fetch fresh record from DB if possible (for non-admin users)
    if username != ADMIN_USERNAME:
        try:
            conn = get_connection()
            with conn.cursor() as cursor:
                cursor.execute("SELECT id, username, role FROM users WHERE id = %s AND username = %s", (user_id, username))
                db_user = cursor.fetchone()
                if db_user:
                    username = db_user[1]
                    role = normalize_role(db_user[2])
            conn.close()
        except Exception:
            pass
    else:
        role = ROLE_ADMIN

    if not role:
        raise HTTPException(
            status_code=403,
            detail="User account does not have a valid role."
        )

    user_data = {
        "id": user_id,
        "user_id": user_id,
        "username": username,
        "name": username,
        "role": role
    }

    return {
        "authenticated": True,
        "user": user_data,
        "user_id": user_id,
        "username": username,
        "role": role
    }
