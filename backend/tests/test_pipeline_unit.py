import unittest
import os
import sys

# Ensure backend directory is in path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from app.services.preprocessing import (
    remove_email,
    remove_phone,
    remove_names_and_locations,
    split_into_sentences
)
from app.services.skill_extractor import extract_skills
from app.services.grader import calculate_score, generate_summary
from app.services.decision import make_decision, calculate_job_match
from app.services.sbert_service import get_embedding, calculate_similarity
from app.services.reranker import sigmoid, score_pair, rerank_candidates
from app.routes.resume import calculate_final_job_score, MAX_FILE_SIZE
from app.auth import require_authentication, AUTH_TOKEN
from fastapi import HTTPException
from ml.ml_service import predict_resume


class TestPreprocessingAndPIIRedaction(unittest.TestCase):
    """Tests PII redaction and text cleaning pipeline."""

    def test_email_redaction(self):
        text = "Contact candidate at test.candidate@gmail.com for interview."
        redacted = remove_email(text)
        self.assertIn("[EMAIL]", redacted)
        self.assertNotIn("test.candidate@gmail.com", redacted)

    def test_phone_redaction(self):
        text = "Phone number is +91 9876543210 or 8765432109."
        redacted = remove_phone(text)
        self.assertIn("[PHONE]", redacted)
        self.assertNotIn("9876543210", redacted)

    def test_tech_terms_preserved_during_ner_redaction(self):
        text = "John Doe works as a Python and Docker engineer in Bangalore."
        redacted = remove_names_and_locations(text)
        self.assertIn("Python", redacted)
        self.assertIn("Docker", redacted)

    def test_split_into_sentences(self):
        text = "Experienced software engineer. Proficient in Python. Developed REST APIs."
        sentences = split_into_sentences(text)
        self.assertGreaterEqual(len(sentences), 2)


class TestSkillExtraction(unittest.TestCase):
    """Tests technical skill extraction with dictionary and word boundaries."""

    def test_skill_extraction_accurate(self):
        resume = "Hands-on experience in Python, FastAPI, PostgreSQL, Docker and Git."
        skills = extract_skills(resume)
        expected = ["Python", "FastAPI", "PostgreSQL", "Docker", "Git"]
        for s in expected:
            self.assertIn(s, skills)

    def test_word_boundaries(self):
        # 'C' should not match 'Category' or 'Certified'
        resume = "Certified project manager in healthcare categories."
        skills = extract_skills(resume)
        self.assertNotIn("C", skills)

    def test_empty_resume(self):
        self.assertEqual(extract_skills(""), [])


class TestResumeQualityGrader(unittest.TestCase):
    """Tests 100-point rubric in grader.py."""

    def test_perfect_resume_grade(self):
        classified = [
            {"category": "skills"}, {"category": "skills"}, {"category": "skills"}, # 25
            {"category": "experience"}, {"category": "experience"}, {"category": "experience"}, # 25
            {"category": "education"}, {"category": "education"}, # 20
            {"category": "certification"}, {"category": "certification"}, # 10
            {"category": "objectives"}, # 5
            {"category": "summary"}, # 5
            {"category": "personal_information"} # 10
        ]
        score = calculate_score(classified)
        self.assertEqual(score, 100)

    def test_partial_resume_grade(self):
        classified = [
            {"category": "skills"}, # 12
            {"category": "education"}, # 15
        ]
        score = calculate_score(classified)
        self.assertEqual(score, 27)

    def test_empty_classified_sentences(self):
        self.assertEqual(calculate_score([]), 0)


class TestSBERTSimilarity(unittest.TestCase):
    """Tests SBERT embedding generation and cosine similarity calculation."""

    def test_embedding_shape(self):
        text = "Python developer with machine learning experience."
        emb = get_embedding(text)
        self.assertEqual(emb.shape, (384,))

    def test_identical_similarity(self):
        text = "FastAPI backend microservices architecture"
        emb = get_embedding(text)
        sim = calculate_similarity(emb, emb)
        self.assertAlmostEqual(sim, 100.0, delta=1.0)

    def test_dissimilar_texts(self):
        emb_tech = get_embedding("Senior Kubernetes and Cloud DevOps architect")
        emb_chef = get_embedding("Executive French pastry chef baking croissants")
        sim = calculate_similarity(emb_tech, emb_chef)
        self.assertLess(sim, 50.0)


class TestScreeningDecisionRules(unittest.TestCase):
    """Tests make_decision thresholds: SHORTLIST, REJECT, REVIEW."""

    def test_shortlist(self):
        # score >= 75 and match >= 70
        self.assertEqual(make_decision(75, 70), "SHORTLIST")
        self.assertEqual(make_decision(85, 90), "SHORTLIST")

    def test_reject_low_score(self):
        # score < 50
        self.assertEqual(make_decision(49, 80), "REJECT")

    def test_reject_low_match(self):
        # match < 40
        self.assertEqual(make_decision(80, 39), "REJECT")

    def test_review_borderline(self):
        # Not meeting shortlist and not meeting reject
        self.assertEqual(make_decision(70, 65), "REVIEW")
        self.assertEqual(make_decision(55, 55), "REVIEW")


class TestHybridScoringPipelineFormula(unittest.TestCase):
    """Tests exact 4-part scoring weights."""

    def test_scoring_weights(self):
        # 40% skill match + 30% SBERT + 20% resume quality + 10% ML confidence
        # Skill=100 (40), SBERT=100 (30), Quality=100 (20), ML=100 (10) -> 100.0
        final = calculate_final_job_score(
            skill_match=100.0,
            sbert_similarity=100.0,
            resume_quality=100.0,
            ml_confidence=100.0
        )
        self.assertEqual(final, 100.0)

    def test_partial_weights(self):
        # Skill=80 (32.0), SBERT=70 (21.0), Quality=60 (12.0), ML=90 (9.0)
        # Total = 32 + 21 + 12 + 9 = 74.0
        final = calculate_final_job_score(
            skill_match=80.0,
            sbert_similarity=70.0,
            resume_quality=60.0,
            ml_confidence=90.0
        )
        self.assertEqual(final, 74.0)


class TestCrossEncoderReranker(unittest.TestCase):
    """Tests Cross-Encoder reranking service."""

    def test_sigmoid_scaling(self):
        self.assertEqual(sigmoid(0.0), 50.0)
        self.assertGreater(sigmoid(3.0), 90.0)
        self.assertLess(sigmoid(-3.0), 10.0)

    def test_score_pair(self):
        query = "Python developer with FastAPI"
        good_doc = "Experienced Python engineer building REST APIs with FastAPI"
        bad_doc = "Pastry chef baking bread"
        score_good = score_pair(query, good_doc)
        score_bad = score_pair(query, bad_doc)
        self.assertGreater(score_good, score_bad)

    def test_rerank_candidates(self):
        query = "Senior Python Developer with Docker and PostgreSQL"
        candidates = [
            {"candidate_id": 1, "raw_text": "Experienced Python engineer with Docker and PostgreSQL", "score": 70},
            {"candidate_id": 2, "raw_text": "Graphic designer specialized in Photoshop", "score": 85}
        ]
        reranked = rerank_candidates(query, candidates)
        self.assertEqual(len(reranked), 2)
        # Python engineer should be ranked #1 after reranking
        self.assertEqual(reranked[0]["candidate_id"], 1)
        self.assertEqual(reranked[0]["reranked_rank"], 1)


class TestMLClassifier(unittest.TestCase):
    """Tests pre-trained TF-IDF + Logistic Regression resume classifier."""

    def test_ml_prediction_output(self):
        text = "Python SQL pandas NumPy machine learning scikit-learn FastAPI"
        result = predict_resume(text)
        self.assertIn("prediction", result)
        self.assertIn("confidence", result)
        self.assertIsInstance(result["confidence"], float)
        self.assertGreaterEqual(result["confidence"], 0.0)
        self.assertLessEqual(result["confidence"], 100.0)


class TestSecurityAndValidation(unittest.TestCase):
    """Tests authentication and upload constraints."""

    def test_max_file_size_constant(self):
        self.assertEqual(MAX_FILE_SIZE, 10 * 1024 * 1024)

    def test_auth_success(self):
        self.assertTrue(require_authentication(f"Bearer {AUTH_TOKEN}"))

    def test_auth_missing_header(self):
        with self.assertRaises(HTTPException) as ctx:
            require_authentication(None)
        self.assertEqual(ctx.exception.status_code, 401)

    def test_auth_invalid_token(self):
        with self.assertRaises(HTTPException) as ctx:
            require_authentication("Bearer invalid-token-xyz")
        self.assertEqual(ctx.exception.status_code, 401)


if __name__ == "__main__":
    unittest.main()
