from fastapi import Header, HTTPException
import os
import hmac
import hashlib
import time
import base64
import json


# =========================================================
# LOGIN CREDENTIALS & CONSTANTS
# =========================================================

ADMIN_USERNAME = os.getenv("ADMIN_USERNAME", "admin")
ADMIN_PASSWORD = os.getenv("ADMIN_PASSWORD", "admin")
AUTH_TOKEN = os.getenv("AUTH_TOKEN", "admin-token")
SECRET_KEY = os.getenv("SECRET_KEY", "ai-resume-screening-secret-2026").encode("utf-8")

ROLE_JOB_SEEKER = "job_seeker"
ROLE_RECRUITER = "recruiter"
ROLE_ADMIN = "admin"
VALID_ROLES = {ROLE_JOB_SEEKER, ROLE_RECRUITER, ROLE_ADMIN}


def normalize_role(role: str | None) -> str | None:
    """
    Canonicalize role strings to 'job_seeker', 'recruiter', or 'admin'.
    Handles variations like 'jobseeker', 'candidate', 'administrator', 'hiring_manager'.
    Returns None for invalid or unknown roles. Unknown roles must not be granted recruiter access.
    """
    if not role:
        return None
    r = str(role).strip().lower().replace("-", "_").replace(" ", "_")
    if r in ("jobseeker", "job_seeker", "candidate"):
        return ROLE_JOB_SEEKER
    if r in ("recruiter", "hiring_manager"):
        return ROLE_RECRUITER
    if r in ("admin", "administrator"):
        return ROLE_ADMIN
    return None


# =========================================================
# TOKEN HELPERS
# =========================================================

def generate_user_token(user_id: int, username: str, role: str) -> str:
    """
    Generate a signed user session token containing user_id, username, and role.
    """
    canonical_role = normalize_role(role)
    payload = {
        "user_id": user_id,
        "username": username,
        "role": canonical_role,
        "ts": int(time.time())
    }
    raw = json.dumps(payload, separators=(',', ':')).encode("utf-8")
    payload_b64 = base64.urlsafe_b64encode(raw).decode("utf-8").rstrip("=")
    sig = hmac.new(SECRET_KEY, payload_b64.encode("utf-8"), hashlib.sha256).hexdigest()[:32]
    return f"usr.{payload_b64}.{sig}"


def decode_user_token(token: str) -> dict | None:
    """
    Validate and decode a bearer token into user credentials.
    Supports both backward-compatible static AUTH_TOKEN and dynamic signed tokens.
    """
    if not token:
        return None

    if token == AUTH_TOKEN:
        return {
            "user_id": 1,
            "username": ADMIN_USERNAME,
            "role": ROLE_ADMIN
        }

    if not token.startswith("usr."):
        return None

    parts = token.split(".")
    if len(parts) != 3:
        return None

    _, payload_b64, sig = parts

    expected_sig = hmac.new(SECRET_KEY, payload_b64.encode("utf-8"), hashlib.sha256).hexdigest()[:32]
    if not hmac.compare_digest(sig, expected_sig):
        return None

    try:
        pad = len(payload_b64) % 4
        if pad:
            payload_b64 += "=" * (4 - pad)
        data = json.loads(base64.urlsafe_b64decode(payload_b64.encode("utf-8")).decode("utf-8"))
        return {
            "user_id": data.get("user_id"),
            "username": data.get("username"),
            "role": normalize_role(data.get("role"))
        }
    except Exception:
        return None


# =========================================================
# FASTAPI DEPENDENCIES
# =========================================================

def get_current_user(
    authorization: str | None = Header(default=None)
) -> dict:
    """
    Resolve authenticated user from Authorization header.
    Expected header: Authorization: Bearer <token>
    """
    if not authorization:
        raise HTTPException(
            status_code=401,
            detail="Authentication required"
        )

    token = authorization[7:].strip() if authorization.startswith("Bearer ") else authorization.strip()
    user = decode_user_token(token)

    if not user:
        raise HTTPException(
            status_code=401,
            detail="Invalid authentication token"
        )

    return user


def require_authentication(
    authorization: str | None = Header(default=None)
) -> bool:
    """
    Protect API endpoints requiring any valid authenticated user.
    """
    get_current_user(authorization)
    return True


def require_roles(allowed_roles: list[str]):
    """
    Dependency factory requiring user to possess one of the allowed roles.
    """
    def role_dependency(
        authorization: str | None = Header(default=None)
    ) -> dict:
        user = get_current_user(authorization)
        if user.get("role") not in allowed_roles:
            raise HTTPException(
                status_code=403,
                detail=f"Forbidden: role '{user.get('role')}' does not have access to this resource"
            )
        return user

    return role_dependency
