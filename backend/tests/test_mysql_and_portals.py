import unittest
from unittest.mock import MagicMock, patch
import os
import re

import app.database as db_module
from app.auth import generate_user_token, decode_user_token, ROLE_JOB_SEEKER, ROLE_RECRUITER, ROLE_ADMIN, VALID_ROLES
import app.services.database_service as db_service


class TestMySQLAndPortals(unittest.TestCase):
    """
    Test suite verifying MySQL 8.0 compatibility, query refactoring (lastrowid, CASE WHEN),
    and role portal authentication enforcement.
    """

    def test_mysql_configuration(self):
        """Verify database module exposes MySQL 8 configuration and PyMySQL connection."""
        self.assertTrue(hasattr(db_module, "MYSQL_HOST"))
        self.assertTrue(hasattr(db_module, "MYSQL_PORT"))
        self.assertTrue(hasattr(db_module, "MYSQL_USER"))
        self.assertTrue(hasattr(db_module, "MYSQL_DATABASE"))
        self.assertEqual(db_module.MYSQL_PORT, 3306)
        self.assertEqual(db_module.pymysql.__name__, "pymysql")

    def test_no_postgres_returning_or_filter(self):
        """Verify no files in backend/app/ contain PostgreSQL-specific RETURNING or FILTER."""
        app_dir = os.path.join(os.path.dirname(__file__), "..", "app")
        for root, _, files in os.walk(app_dir):
            for file in files:
                if file.endswith(".py") and not file.endswith("_backup.py") and file != "migrate_schema.py":
                    file_path = os.path.join(root, file)
                    with open(file_path, "r", encoding="utf-8") as f:
                        content = f.read()
                        self.assertNotIn(
                            "RETURNING",
                            content,
                            f"Postgres 'RETURNING' found in {file}"
                        )
                        self.assertNotIn(
                            "FILTER (",
                            content,
                            f"Postgres 'FILTER (' found in {file}"
                        )

    def test_mysql_ddl_schema_tables(self):
        """Verify init_mysql.sql defines all 6 tables from Chapter 5.6 + skill gaps with MySQL syntax."""
        sql_path = os.path.join(os.path.dirname(__file__), "..", "init_mysql.sql")
        self.assertTrue(os.path.exists(sql_path), "init_mysql.sql must exist")

        with open(sql_path, "r", encoding="utf-8") as f:
            ddl_content = f.read()

        required_tables = [
            "users",
            "jobs",
            "candidates",
            "resumes",
            "evaluations",
            "job_recommendations",
            "candidate_skill_gaps"
        ]
        for tbl in required_tables:
            self.assertIn(f"CREATE TABLE IF NOT EXISTS {tbl}", ddl_content)

        # Ensure MySQL specific types are present
        self.assertIn("AUTO_INCREMENT", ddl_content)
        self.assertIn("LONGTEXT", ddl_content)
        self.assertIn("ENGINE=InnoDB", ddl_content)
        self.assertNotIn("SERIAL PRIMARY KEY", ddl_content)

    @patch("app.services.database_service.get_connection")
    def test_save_candidate_uses_lastrowid(self, mock_get_conn):
        """Verify save_candidate uses cursor.lastrowid instead of fetchone/RETURNING."""
        mock_conn = MagicMock()
        mock_cursor = MagicMock()
        mock_cursor.lastrowid = 101
        # When checking existing by candidate_code, return None
        mock_cursor.fetchone.return_value = None
        mock_conn.cursor.return_value.__enter__.return_value = mock_cursor
        mock_get_conn.return_value = mock_conn

        cand_id = db_service.save_candidate(
            candidate_code="CAND-0101",
            name="Alice Smith",
            email="alice@example.com",
            phone="1234567890",
            skills="Python, SQL",
            education="B.S. CS"
        )
        self.assertEqual(cand_id, 101)
        mock_conn.commit.assert_called_once()

    @patch("app.services.database_service.get_connection")
    def test_save_resume_uses_lastrowid(self, mock_get_conn):
        """Verify save_resume uses cursor.lastrowid."""
        mock_conn = MagicMock()
        mock_cursor = MagicMock()
        mock_cursor.lastrowid = 202
        mock_conn.cursor.return_value = mock_cursor
        mock_get_conn.return_value = mock_conn

        res_id = db_service.save_resume(
            candidate_id=101,
            filename="alice_resume.pdf",
            extracted_text="Alice resume raw text",
            clean_text="Alice resume clean text"
        )
        self.assertEqual(res_id, 202)
        mock_conn.commit.assert_called_once()

    @patch("app.services.database_service.get_connection")
    def test_save_evaluation_uses_lastrowid(self, mock_get_conn):
        """Verify save_evaluation uses cursor.lastrowid."""
        mock_conn = MagicMock()
        mock_cursor = MagicMock()
        mock_cursor.lastrowid = 303
        mock_conn.cursor.return_value.__enter__.return_value = mock_cursor
        mock_get_conn.return_value = mock_conn

        eval_id = db_service.save_evaluation(
            resume_id=202,
            job_id=1,
            score=88.5,
            match_percentage=85.0,
            summary="Strong candidate",
            decision="SHORTLIST",
            ml_prediction="Software",
            ml_confidence=92.0
        )
        self.assertEqual(eval_id, 303)
        mock_conn.commit.assert_called_once()

    @patch("app.services.database_service.get_connection")
    def test_save_skill_gap_mysql_upsert(self, mock_get_conn):
        """Verify save_skill_gap executes ON DUPLICATE KEY UPDATE with lastrowid."""
        mock_conn = MagicMock()
        mock_cursor = MagicMock()
        mock_cursor.lastrowid = 404
        mock_conn.cursor.return_value = mock_cursor
        mock_get_conn.return_value = mock_conn

        gap_id = db_service.save_skill_gap(
            candidate_id=101,
            matched_skills=["Python", "FastAPI"],
            missing_skills=["Docker"],
            recommendations=["Learn containerization"]
        )
        self.assertEqual(gap_id, 404)
        mock_conn.commit.assert_called_once()
        # Verify query had ON DUPLICATE KEY UPDATE
        sql_called = mock_cursor.execute.call_args[0][0]
        self.assertIn("ON DUPLICATE KEY UPDATE", sql_called)

    @patch("app.services.database_service.get_connection")
    def test_save_job_recommendation_uses_lastrowid(self, mock_get_conn):
        """Verify save_job_recommendation uses cursor.lastrowid."""
        mock_conn = MagicMock()
        mock_cursor = MagicMock()
        mock_cursor.lastrowid = 505
        mock_conn.cursor.return_value.__enter__.return_value = mock_cursor
        mock_get_conn.return_value = mock_conn

        rec_id = db_service.save_job_recommendation(
            candidate_id=101,
            job_id=2,
            similarity_score=94.2
        )
        self.assertEqual(rec_id, 505)
        mock_conn.commit.assert_called_once()

    def test_portal_roles_and_jwt_tokens(self):
        """Verify role separation and JWT tokens for job_seeker, recruiter, and admin."""
        for role in VALID_ROLES:
            token = generate_user_token(user_id=12, username="test_user", role=role)
            payload = decode_user_token(token)
            self.assertEqual(payload["role"], role)
            self.assertEqual(payload["username"], "test_user")
            self.assertEqual(payload["user_id"], 12)

        self.assertIn("job_seeker", VALID_ROLES)
        self.assertIn("recruiter", VALID_ROLES)
        self.assertIn("admin", VALID_ROLES)

    def test_normalize_role_canonicalization(self):
        """Verify non-standard role aliases (jobseeker, candidate, etc.) normalize to canonical roles."""
        from app.auth import normalize_role
        self.assertEqual(normalize_role("jobseeker"), "job_seeker")
        self.assertEqual(normalize_role("job_seeker"), "job_seeker")
        self.assertEqual(normalize_role("candidate"), "job_seeker")
        self.assertEqual(normalize_role("recruiter"), "recruiter")
        self.assertEqual(normalize_role("admin"), "admin")
        self.assertEqual(normalize_role("administrator"), "admin")
        self.assertEqual(normalize_role("hiring_manager"), "recruiter")
        self.assertIsNone(normalize_role(None))
        self.assertIsNone(normalize_role("unknown_role"))
        self.assertIsNone(normalize_role("guest"))

    def test_unknown_role_token_decodes_to_none(self):
        """Verify tokens with unknown or tampered roles decode with role=None and cannot access protected portals."""
        token = generate_user_token(user_id=99, username="intruder", role="hacker")
        payload = decode_user_token(token)
        self.assertIsNotNone(payload)
        self.assertIsNone(payload["role"])


if __name__ == "__main__":
    unittest.main()
