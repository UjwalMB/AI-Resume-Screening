import unittest
from unittest.mock import MagicMock, patch
from fastapi import HTTPException

from app.auth import (
    ROLE_JOB_SEEKER,
    ROLE_RECRUITER,
    ROLE_ADMIN,
    VALID_ROLES,
    normalize_role,
    generate_user_token,
    decode_user_token,
    get_current_user,
    require_roles
)
from app.routes.auth import signup, login, me, SignupRequest, LoginRequest


class TestRoleAuthFlow(unittest.TestCase):
    """
    Comprehensive test suite verifying role normalization, strict role segregation,
    token generation/decoding, role-based endpoint protection, and prevention of unknown
    role escalation to Recruiter.
    """

    def test_normalize_role_strictness(self):
        """Unknown or falsy roles must NEVER be granted Recruiter or any valid role."""
        # Valid variants
        self.assertEqual(normalize_role("job_seeker"), ROLE_JOB_SEEKER)
        self.assertEqual(normalize_role("jobseeker"), ROLE_JOB_SEEKER)
        self.assertEqual(normalize_role("candidate"), ROLE_JOB_SEEKER)
        self.assertEqual(normalize_role("Job Seeker"), ROLE_JOB_SEEKER)
        self.assertEqual(normalize_role("recruiter"), ROLE_RECRUITER)
        self.assertEqual(normalize_role("Recruiter"), ROLE_RECRUITER)
        self.assertEqual(normalize_role("hiring_manager"), ROLE_RECRUITER)
        self.assertEqual(normalize_role("hiring manager"), ROLE_RECRUITER)
        self.assertEqual(normalize_role("admin"), ROLE_ADMIN)
        self.assertEqual(normalize_role("administrator"), ROLE_ADMIN)

        # Invalid / unknown roles must return None
        self.assertIsNone(normalize_role(None))
        self.assertIsNone(normalize_role(""))
        self.assertIsNone(normalize_role("   "))
        self.assertIsNone(normalize_role("guest"))
        self.assertIsNone(normalize_role("superuser"))
        self.assertIsNone(normalize_role("unknown"))
        self.assertIsNone(normalize_role("undefined"))

    def test_role_tokens_and_security(self):
        """Tokens must preserve exact roles and reject unauthorized role decoding."""
        recruiter_token = generate_user_token(10, "recruiter_jane", "recruiter")
        recruiter_user = decode_user_token(recruiter_token)
        self.assertEqual(recruiter_user["role"], "recruiter")
        self.assertEqual(recruiter_user["username"], "recruiter_jane")

        candidate_token = generate_user_token(20, "seeker_john", "job_seeker")
        candidate_user = decode_user_token(candidate_token)
        self.assertEqual(candidate_user["role"], "job_seeker")
        self.assertEqual(candidate_user["username"], "seeker_john")

        # Unknown role token decodes to role=None
        invalid_token = generate_user_token(30, "unknown_user", "bad_role")
        invalid_user = decode_user_token(invalid_token)
        self.assertIsNotNone(invalid_user)
        self.assertIsNone(invalid_user["role"])

    def test_require_roles_enforcement(self):
        """Recruiters cannot access job seeker routes; Job seekers cannot access recruiter routes."""
        recruiter_token = generate_user_token(10, "recruiter_jane", "recruiter")
        candidate_token = generate_user_token(20, "seeker_john", "job_seeker")
        unknown_token = generate_user_token(30, "intruder", "anonymous")

        recruiter_auth = f"Bearer {recruiter_token}"
        candidate_auth = f"Bearer {candidate_token}"
        unknown_auth = f"Bearer {unknown_token}"

        recruiter_guard = require_roles([ROLE_RECRUITER, ROLE_ADMIN])
        candidate_guard = require_roles([ROLE_JOB_SEEKER, ROLE_ADMIN])

        # Recruiter accesses recruiter route: Allowed
        user = recruiter_guard(recruiter_auth)
        self.assertEqual(user["role"], "recruiter")

        # Recruiter accesses candidate route: 403 Forbidden
        with self.assertRaises(HTTPException) as ctx:
            candidate_guard(recruiter_auth)
        self.assertEqual(ctx.exception.status_code, 403)

        # Candidate accesses candidate route: Allowed
        user = candidate_guard(candidate_auth)
        self.assertEqual(user["role"], "job_seeker")

        # Candidate accesses recruiter route: 403 Forbidden
        with self.assertRaises(HTTPException) as ctx:
            recruiter_guard(candidate_auth)
        self.assertEqual(ctx.exception.status_code, 403)

        # Unknown role accesses recruiter route: 403 Forbidden
        with self.assertRaises(HTTPException) as ctx:
            recruiter_guard(unknown_auth)
        self.assertEqual(ctx.exception.status_code, 403)

        # Missing authorization header: 401 Unauthorized
        with self.assertRaises(HTTPException) as ctx:
            recruiter_guard(None)
        self.assertEqual(ctx.exception.status_code, 401)

    @patch("app.routes.auth.get_connection")
    def test_signup_validation(self, mock_get_conn):
        """Signup validates role and prevents registration with unknown role."""
        # Attempting signup with unknown role raises 400
        req = SignupRequest(username="newuser", password="securepassword", role="superuser")
        with self.assertRaises(HTTPException) as ctx:
            signup(req)
        self.assertEqual(ctx.exception.status_code, 400)
        self.assertIn("Invalid role", ctx.exception.detail)


if __name__ == "__main__":
    unittest.main()
