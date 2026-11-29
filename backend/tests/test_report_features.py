import unittest
import os
import sys
import tempfile
import docx

# Ensure backend directory is in python path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from app.services.parser import extract_text, extract_text_from_docx, extract_text_from_pdf
from app.services.preprocessing import (
    split_into_sentences,
    tokenize_words_nltk,
    remove_stopwords_nltk,
    remove_names_and_locations,
    remove_email,
    remove_phone
)
from app.auth import (
    generate_user_token,
    decode_user_token,
    ROLE_JOB_SEEKER,
    ROLE_RECRUITER,
    ROLE_ADMIN,
    AUTH_TOKEN
)
from app.services.reranker import rerank_candidates, score_pair, sigmoid


class TestDocxAndMultiFormatParser(unittest.TestCase):
    """Verifies DOCX parsing via python-docx alongside PyMuPDF."""

    def test_docx_extraction_paragraphs_and_tables(self):
        doc = docx.Document()
        doc.add_heading("Candidate Resume", level=1)
        doc.add_paragraph("Full stack software developer with expertise in FastAPI and Docker.")
        table = doc.add_table(rows=2, cols=2)
        table.rows[0].cells[0].text = "Technical Skills"
        table.rows[0].cells[1].text = "Python, SQL, PostgreSQL"
        table.rows[1].cells[0].text = "Education"
        table.rows[1].cells[1].text = "Bachelor of Technology"

        with tempfile.NamedTemporaryFile(suffix=".docx", delete=False) as f:
            temp_path = f.name
        doc.save(temp_path)

        try:
            extracted = extract_text(temp_path)
            self.assertIn("Candidate Resume", extracted)
            self.assertIn("FastAPI", extracted)
            self.assertIn("Technical Skills", extracted)
            self.assertIn("PostgreSQL", extracted)
            self.assertIn("Bachelor of Technology", extracted)
        finally:
            if os.path.exists(temp_path):
                os.remove(temp_path)

    def test_unsupported_file_extension_raises_error(self):
        with self.assertRaises(ValueError):
            extract_text("candidate_resume.txt")


class TestDualNLPPipeline(unittest.TestCase):
    """Verifies NLTK tokenization & stopwords combined with spaCy NER."""

    def test_nltk_word_tokenization(self):
        text = "Machine learning algorithms screen resumes effectively."
        tokens = tokenize_words_nltk(text)
        self.assertIn("Machine", tokens)
        self.assertIn("algorithms", tokens)
        self.assertGreaterEqual(len(tokens), 5)

    def test_nltk_stopwords_removal(self):
        text = "This is a great candidate with an experience in Python"
        cleaned = remove_stopwords_nltk(text)
        self.assertIn("Python", cleaned)
        self.assertIn("great", cleaned)
        # 'is', 'a', 'an' should be filtered
        words = cleaned.lower().split()
        self.assertNotIn("is", words)
        self.assertNotIn("an", words)

    def test_nltk_sentence_split(self):
        text = "Rahul Sharma is a data scientist. He works at Acme Corp in Bengaluru. His skills include PyTorch."
        sentences = split_into_sentences(text)
        self.assertGreaterEqual(len(sentences), 3)

    def test_spacy_ner_protects_technical_skills(self):
        text = "Aarav Patil works with Python, Docker, and PostgreSQL in Mumbai."
        redacted = remove_names_and_locations(text)
        self.assertIn("Python", redacted)
        self.assertIn("Docker", redacted)
        self.assertIn("PostgreSQL", redacted)
        self.assertIn("[NAME]", redacted)


class TestMultiRoleAuthentication(unittest.TestCase):
    """Verifies token generation, decoding, and 3-tier RBAC."""

    def test_generate_and_decode_job_seeker_token(self):
        token = generate_user_token(42, "candidate_jane", ROLE_JOB_SEEKER)
        self.assertTrue(token.startswith("usr."))
        decoded = decode_user_token(token)
        self.assertIsNotNone(decoded)
        self.assertEqual(decoded["user_id"], 42)
        self.assertEqual(decoded["username"], "candidate_jane")
        self.assertEqual(decoded["role"], ROLE_JOB_SEEKER)

    def test_generate_and_decode_recruiter_token(self):
        token = generate_user_token(10, "recruiter_bob", ROLE_RECRUITER)
        decoded = decode_user_token(token)
        self.assertIsNotNone(decoded)
        self.assertEqual(decoded["role"], ROLE_RECRUITER)

    def test_admin_fallback_token_compatibility(self):
        decoded = decode_user_token(AUTH_TOKEN)
        self.assertIsNotNone(decoded)
        self.assertEqual(decoded["role"], ROLE_ADMIN)

    def test_tampered_token_rejected(self):
        token = generate_user_token(5, "user", ROLE_RECRUITER)
        tampered = token[:-4] + "xxxx"
        decoded = decode_user_token(tampered)
        self.assertIsNone(decoded)


class TestCrossEncoderReranking(unittest.TestCase):
    """Verifies Cross-Encoder precision reranking with Sigmoid scaling."""

    def test_sigmoid_scaling_range(self):
        self.assertAlmostEqual(sigmoid(0.0), 50.0, places=1)
        self.assertGreater(sigmoid(5.0), 95.0)
        self.assertLess(sigmoid(-5.0), 5.0)

    def test_rerank_candidates_ordering(self):
        job = "Senior Python Backend Developer with FastAPI, PostgreSQL, and Docker."
        candidates = [
            {
                "candidate_id": 1,
                "candidate_code": "CAND-001",
                "raw_text": "Expert Python programmer with 5 years in FastAPI and PostgreSQL backend services.",
                "score": 80
            },
            {
                "candidate_id": 2,
                "candidate_code": "CAND-002",
                "raw_text": "Marketing coordinator specializing in content writing and social media campaigns.",
                "score": 40
            }
        ]
        reranked = rerank_candidates(job, candidates)
        self.assertEqual(len(reranked), 2)
        self.assertEqual(reranked[0]["candidate_id"], 1)
        self.assertGreater(reranked[0]["cross_encoder_score"], reranked[1]["cross_encoder_score"])
        self.assertIn("rerank_score", reranked[0])
        self.assertIn("reranked_rank", reranked[0])


if __name__ == "__main__":
    unittest.main()
