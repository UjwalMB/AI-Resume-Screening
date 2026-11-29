from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from typing import Optional

from app.database import get_connection
from app.auth import (
    require_authentication,
    get_current_user,
    require_roles,
    ROLE_JOB_SEEKER,
    ROLE_RECRUITER,
    ROLE_ADMIN
)
from app.services.database_service import (
    save_job_recommendation,
    get_candidate_recommendations,
    get_candidate_by_user_id
)

from app.services.preprocessing import split_into_sentences
from app.services.classifier import classify_sentence
from app.services.job_recommender import recommend_jobs
from app.services.ats_analyzer import analyze_ats_resume
from app.services.reranker import rerank_candidates

import ast
import json


# =========================================================
# ROUTER
# =========================================================

router = APIRouter(
    prefix="/candidates",
    tags=["Candidates"]
)


# =========================================================
# HELPER
# =========================================================

def parse_list(value):

    if value is None:
        return []

    # Already a Python list
    if isinstance(value, list):
        return value

    # Tuple
    if isinstance(value, tuple):
        return list(value)

    # JSON / text
    if isinstance(value, str):

        value = value.strip()

        if not value:
            return []

        # -------------------------------------------------
        # Try JSON
        # -------------------------------------------------

        try:

            parsed = json.loads(value)

            if isinstance(parsed, list):
                return parsed

            if isinstance(parsed, dict):
                return [parsed]

        except Exception:
            pass

        # -------------------------------------------------
        # Try Python format
        # -------------------------------------------------

        try:

            parsed = ast.literal_eval(value)

            if isinstance(parsed, list):
                return parsed

            if isinstance(parsed, dict):
                return [parsed]

        except Exception:
            pass

        # -------------------------------------------------
        # Comma-separated string
        # -------------------------------------------------

        return [
            item.strip()
            for item in value.split(",")
            if item.strip()
        ]

    return []


# =========================================================
# CANDIDATE PORTAL: MY PROFILE & RECOMMENDATIONS
# =========================================================

@router.get("/portal/me")
def get_my_candidate_profile(
    current_user: dict = Depends(get_current_user)
):
    user_id = current_user.get("user_id")
    connection = get_connection()
    try:
        with connection.cursor() as cursor:
            # 1. Candidate record
            cursor.execute(
                """
                SELECT id, candidate_code, name, email, phone, skills, education, created_at
                FROM candidates
                WHERE user_id = %s
                ORDER BY id DESC LIMIT 1;
                """,
                (user_id,)
            )
            cand_row = cursor.fetchone()

            if not cand_row:
                return {
                    "has_profile": False,
                    "user_id": user_id,
                    "username": current_user.get("username"),
                    "candidate": None,
                    "resume": None,
                    "evaluation": None,
                    "skill_gap": None,
                    "recommendations": []
                }

            candidate_id = cand_row[0]
            candidate_data = {
                "id": cand_row[0],
                "candidate_code": cand_row[1],
                "name": cand_row[2] or current_user.get("username"),
                "email": cand_row[3],
                "phone": cand_row[4],
                "skills": cand_row[5],
                "education": cand_row[6],
                "created_at": str(cand_row[7]) if cand_row[7] else None
            }

            # 2. Latest resume
            cursor.execute(
                """
                SELECT id, filename, raw_text, redacted_text, created_at
                FROM resumes
                WHERE candidate_id = %s
                ORDER BY id DESC LIMIT 1;
                """,
                (candidate_id,)
            )
            res_row = cursor.fetchone()
            resume_data = None
            resume_id = None
            if res_row:
                resume_id = res_row[0]
                resume_data = {
                    "id": res_row[0],
                    "filename": res_row[1],
                    "created_at": str(res_row[4]) if res_row[4] else None
                }

            # 3. Latest evaluation
            eval_data = None
            if resume_id:
                cursor.execute(
                    """
                    SELECT id, job_id, score, match_percentage, summary, decision, ml_prediction, ml_confidence, created_at
                    FROM evaluations
                    WHERE resume_id = %s
                    ORDER BY id DESC LIMIT 1;
                    """,
                    (resume_id,)
                )
                ev_row = cursor.fetchone()
                if ev_row:
                    eval_data = {
                        "id": ev_row[0],
                        "job_id": ev_row[1],
                        "score": ev_row[2],
                        "match_percentage": float(ev_row[3]) if ev_row[3] is not None else 0.0,
                        "summary": ev_row[4],
                        "decision": ev_row[5],
                        "ml_prediction": ev_row[6],
                        "ml_confidence": float(ev_row[7]) if ev_row[7] is not None else 0.0,
                        "created_at": str(ev_row[8]) if ev_row[8] else None
                    }

            # 4. Skill gap
            cursor.execute(
                """
                SELECT matched_skills, missing_skills, recommendations
                FROM candidate_skill_gaps
                WHERE candidate_id = %s
                ORDER BY id DESC LIMIT 1;
                """,
                (candidate_id,)
            )
            gap_row = cursor.fetchone()
            gap_data = None
            if gap_row:
                gap_data = {
                    "matched_skills": parse_list(gap_row[0]),
                    "missing_skills": parse_list(gap_row[1]),
                    "recommendations": parse_list(gap_row[2])
                }

            # 5. Stored job recommendations
            cursor.execute(
                """
                SELECT
                    jr.id,
                    jr.job_id,
                    jr.similarity_score,
                    jr.created_at,
                    j.title,
                    j.description,
                    j.required_skills,
                    COALESCE(j.experience, '1-3 Years'),
                    COALESCE(j.location, 'Remote')
                FROM job_recommendations jr
                JOIN jobs j ON jr.job_id = j.id
                WHERE jr.candidate_id = %s
                ORDER BY jr.similarity_score DESC, jr.id DESC;
                """,
                (candidate_id,)
            )
            rec_rows = cursor.fetchall()
            recommendations = []
            for r in rec_rows:
                recommendations.append({
                    "recommendation_id": r[0],
                    "job_id": r[1],
                    "similarity_score": float(r[2]) if r[2] is not None else 0.0,
                    "created_at": str(r[3]) if r[3] else None,
                    "job_title": r[4],
                    "job_description": r[5],
                    "required_skills": r[6],
                    "experience": r[7],
                    "location": r[8]
                })

            return {
                "has_profile": True,
                "user_id": user_id,
                "username": current_user.get("username"),
                "candidate": candidate_data,
                "resume": resume_data,
                "evaluation": eval_data,
                "skill_gap": gap_data,
                "recommendations": recommendations
            }
    finally:
        connection.close()


@router.post("/portal/recommendations/refresh")
def refresh_candidate_recommendations(
    use_reranker: bool = False,
    current_user: dict = Depends(get_current_user)
):
    user_id = current_user.get("user_id")
    connection = get_connection()
    try:
        with connection.cursor() as cursor:
            cursor.execute(
                """
                SELECT c.id, r.raw_text
                FROM candidates c
                JOIN resumes r ON c.id = r.candidate_id
                WHERE c.user_id = %s
                ORDER BY r.id DESC LIMIT 1;
                """,
                (user_id,)
            )
            row = cursor.fetchone()
            if not row or not row[1]:
                raise HTTPException(status_code=400, detail="No resume uploaded yet for this candidate")

            candidate_id = row[0]
            resume_text = row[1]

        recs = recommend_jobs(resume_text, top_n=5, use_reranker=use_reranker)
        if recs:
            for r in recs:
                rec_job_id = r.get("id") or r.get("job_id")
                score = r.get("match_score") or r.get("similarity_score") or r.get("score") or 0.0
                if rec_job_id:
                    save_job_recommendation(candidate_id, rec_job_id, score)

        return {
            "message": "Recommendations refreshed successfully",
            "candidate_id": candidate_id,
            "recommendations": recs
        }
    finally:
        connection.close()


# =========================================================
# GET ALL CANDIDATES
#
# IMPORTANT:
# This route MUST come before /{candidate_id}
#
# URL:
# GET /candidates/
# =========================================================

@router.get("/")
def get_all_candidates(
    authenticated: bool = Depends(
        require_authentication
    )
):

    connection = get_connection()
    cursor = connection.cursor()

    try:

        # =================================================
        # GET CANDIDATES
        # =================================================

        cursor.execute(
            """
            SELECT

                c.id AS candidate_id,

                c.candidate_code,

                r.id AS resume_id,

                r.filename,

                e.id AS evaluation_id,

                e.job_id,

                j.title AS job_title,

                e.score,

                e.match_percentage,

                e.decision,

                e.created_at

            FROM candidates c

            LEFT JOIN resumes r
                ON r.candidate_id = c.id

            LEFT JOIN evaluations e
                ON e.resume_id = r.id

            LEFT JOIN jobs j
                ON j.id = e.job_id

            ORDER BY
                c.id DESC,
                e.id DESC
            """
        )

        rows = cursor.fetchall()

        candidates = []

        for row in rows:

            # ---------------------------------------------
            # SCORE
            # ---------------------------------------------

            score = (
                float(row[7])
                if row[7] is not None
                else 0
            )

            # ---------------------------------------------
            # MATCH
            # ---------------------------------------------

            match_percentage = (
                float(row[8])
                if row[8] is not None
                else 0
            )

            # ---------------------------------------------
            # DECISION
            # ---------------------------------------------

            decision = (
                row[9]
                if row[9]
                else "REVIEW"
            )

            # ---------------------------------------------
            # CANDIDATE OBJECT
            # ---------------------------------------------

            candidates.append({

                "candidate_id":
                    row[0],

                "candidate_code":
                    row[1],

                "resume_id":
                    row[2],

                "filename":
                    row[3]
                    if row[3]
                    else "N/A",

                "evaluation_id":
                    row[4],

                "job_id":
                    row[5],

                "job_title":
                    row[6]
                    if row[6]
                    else "N/A",

                "score":
                    score,

                "match_percentage":
                    match_percentage,

                "decision":
                    decision,

                "created_at":
                    row[10]

            })

        # =================================================
        # DEBUG
        # =================================================

        print(
            "Candidates returned:",
            len(candidates)
        )

        return candidates

    except Exception as error:

        print(
            "Get all candidates error:",
            error
        )

        raise HTTPException(
            status_code=500,
            detail="Failed to load candidates."
        )

    finally:

        cursor.close()
        connection.close()



# =========================================================
# GET CANDIDATE BY ID
#
# URL:
# GET /candidates/102
# =========================================================

@router.get("/{candidate_id}")
def get_candidate(
    candidate_id: int,
    authenticated: bool = Depends(
        require_authentication
    )
):

    connection = get_connection()
    cursor = connection.cursor()

    try:

        # =================================================
        # DATABASE QUERY
        # =================================================

        cursor.execute(
            """
            SELECT

                c.id AS candidate_id,

                r.id AS resume_id,
                r.filename,
                r.redacted_text,

                e.id AS evaluation_id,
                e.job_id,

                j.title AS job_title,
                j.description AS job_description,
                j.required_skills,

                e.score,
                e.match_percentage,
                e.summary,
                e.decision,
                e.created_at,

                e.ml_prediction,
                e.ml_confidence,

                s.id AS skill_gap_id,
                s.matched_skills,
                s.missing_skills,
                s.recommendations

            FROM candidates c

            LEFT JOIN resumes r
                ON r.candidate_id = c.id

            LEFT JOIN evaluations e
                ON e.resume_id = r.id

            LEFT JOIN jobs j
                ON j.id = e.job_id

            LEFT JOIN candidate_skill_gaps s
                ON s.candidate_id = c.id

            WHERE c.id = %s

            ORDER BY
                e.id DESC,
                s.id DESC

            LIMIT 1
            """,
            (candidate_id,)
        )

        row = cursor.fetchone()

        # =================================================
        # CANDIDATE NOT FOUND
        # =================================================

        if not row:

            raise HTTPException(
                status_code=404,
                detail="Candidate not found"
            )

        # =================================================
        # DEBUG
        # =================================================

        print("\n==============================")
        print("CANDIDATE DETAILS")
        print("==============================")

        print(
            "Candidate ID:",
            row[0]
        )

        print(
            "Resume ID:",
            row[1]
        )

        print(
            "Filename:",
            row[2]
        )

        print(
            "Evaluation ID:",
            row[4]
        )

        print(
            "Job ID:",
            row[5]
        )

        print(
            "Job Title:",
            row[6]
        )

        print(
            "Score:",
            row[9]
        )

        print(
            "Match:",
            row[10]
        )

        print(
            "Decision:",
            row[12]
        )

        print(
            "ML Prediction:",
            row[14]
        )

        print(
            "ML Confidence:",
            row[15]
        )

        print(
            "Skill Gap ID:",
            row[16]
        )

        print(
            "Matched Skills:",
            row[17]
        )

        print(
            "Missing Skills:",
            row[18]
        )

        print(
            "Recommendations:",
            row[19]
        )

        print("==============================\n")


        # =================================================
        # RESUME TEXT
        # =================================================

        resume_text = row[3] or ""


        # =================================================
        # REQUIRED SKILLS
        # =================================================

        required_skills = parse_list(
            row[8]
        )


        # =================================================
        # ATS ANALYSIS
        # =================================================

        ats_analysis = {}

        if resume_text:
            try:
                ats_analysis = analyze_ats_resume(
                    resume_text,
                    required_skills
                )

                print(
                    "ATS Score:",
                    ats_analysis.get("ats_score", 0)
                )

            except Exception as error:
                print(
                    "ATS analysis error:",
                    error
                )

                ats_analysis = {}


        # =================================================
        # MATCHED SKILLS
        # =================================================

        matched_skills = parse_list(
            row[17]
        )


        # =================================================
        # MISSING SKILLS
        # =================================================

        missing_skills = parse_list(
            row[18]
        )


        # =================================================
        # RECOMMENDATIONS
        # =================================================

        recommendations = parse_list(
            row[19]
        )


        # =================================================
        # SENTENCE ANALYSIS
        # =================================================

        classified_sentences = []

        if resume_text:

            try:

                sentences = split_into_sentences(
                    resume_text
                )

                print(
                    "Sentence count:",
                    len(sentences)
                )

                for sentence in sentences:

                    try:

                        category = classify_sentence(
                            sentence
                        )

                    except Exception as error:

                        print(
                            "Classifier error:",
                            error
                        )

                        category = "other"

                    classified_sentences.append({

                        "sentence":
                            sentence,

                        "category":
                            category

                    })

            except Exception as error:

                print(
                    "Sentence analysis error:",
                    error
                )


        # =================================================
        # RECOMMENDED JOBS
        # =================================================

        recommended_jobs = []

        if resume_text:

            try:

                result = recommend_jobs(
                    resume_text,
                    top_n=5
                )

                if isinstance(
                    result,
                    list
                ):

                    recommended_jobs = result

            except Exception as error:

                print(
                    "Recommended jobs error:",
                    error
                )


        # =================================================
        # DECISION
        # =================================================

        decision = (

            row[12]
            if row[12]
            else "REVIEW"

        )


        # =================================================
        # ML PREDICTION
        # =================================================

        ml_prediction = (

            row[14]
            if row[14]
            else "REVIEW"

        )


        # =================================================
        # ML CONFIDENCE
        # =================================================

        ml_confidence = (

            float(row[15])
            if row[15] is not None
            else 0

        )


        # =================================================
        # SYSTEM AGREEMENT
        # =================================================

        systems_agree = (

            str(decision).upper()
            ==
            str(ml_prediction).upper()

        )


        # =================================================
        # SCORE
        # =================================================

        score = (

            float(row[9])
            if row[9] is not None
            else 0

        )


        # =================================================
        # MATCH PERCENTAGE
        # =================================================

        match_percentage = (

            float(row[10])
            if row[10] is not None
            else 0

        )


        # =================================================
        # SUMMARY
        # =================================================

        summary = (

            row[11]
            if row[11]
            else "No summary available."

        )


        # =================================================
        # FINAL RESPONSE
        # =================================================

        response = {

            # -------------------------------------------------
            # BASIC
            # -------------------------------------------------

            "candidate_id":
                row[0],

            "resume_id":
                row[1],

            "filename":
                row[2]
                if row[2]
                else "N/A",

            "evaluation_id":
                row[4],


            # -------------------------------------------------
            # JOB
            # -------------------------------------------------

            "job_id":
                row[5],

            "job_title":
                row[6]
                if row[6]
                else "N/A",

            "job_description":
                row[7]
                if row[7]
                else "",

            "required_skills":
                required_skills,


            # -------------------------------------------------
            # ATS ANALYSIS
            # -------------------------------------------------

            "ats_analysis":
                ats_analysis,


            # -------------------------------------------------
            # SCREENING
            # -------------------------------------------------

            "score":
                score,

            "match_percentage":
                match_percentage,

            "summary":
                summary,

            "decision":
                decision,

            "created_at":
                row[13],


            # -------------------------------------------------
            # ML
            # -------------------------------------------------

            "ml_prediction":
                ml_prediction,

            "ml_confidence":
                ml_confidence,


            # -------------------------------------------------
            # SYSTEM
            # -------------------------------------------------

            "systems_agree":
                systems_agree,


            # -------------------------------------------------
            # SKILL GAP
            # -------------------------------------------------

            "skill_gap_id":
                row[16],

            "skill_gap": {

                "matched_skills":
                    matched_skills,

                "missing_skills":
                    missing_skills,

                "recommendations":
                    recommendations

            },


            # -------------------------------------------------
            # SENTENCE ANALYSIS
            # -------------------------------------------------

            "sentences":
                classified_sentences,


            # -------------------------------------------------
            # RECOMMENDED JOBS
            # -------------------------------------------------

            "recommended_jobs":
                recommended_jobs

        }


        # =================================================
        # DEBUG RESPONSE
        # =================================================

        print(
            "Returning:",
            {

                "candidate_id":
                    response[
                        "candidate_id"
                    ],

                "decision":
                    response[
                        "decision"
                    ],

                "matched_skills":
                    response[
                        "skill_gap"
                    ][
                        "matched_skills"
                    ],

                "missing_skills":
                    response[
                        "skill_gap"
                    ][
                        "missing_skills"
                    ],

                "recommendations":
                    len(
                        response[
                            "skill_gap"
                        ][
                            "recommendations"
                        ]
                    ),

                "sentences":
                    len(
                        response[
                            "sentences"
                        ]
                    ),

                "recommended_jobs":
                    len(
                        response[
                            "recommended_jobs"
                        ]
                    )

            }
        )


        return response


    except HTTPException:

        raise


    except Exception as error:

        print(
            "Candidate API error:",
            error
        )

        raise HTTPException(
            status_code=500,
            detail=str(error)
        )

    finally:

        cursor.close()
        connection.close()


# =========================================================
# CROSS-ENCODER CANDIDATE RERANKING
# =========================================================

class RerankRequest(BaseModel):
    job_id: int
    top_k: Optional[int] = 10


@router.post("/rerank")
def rerank_job_candidates(
    request: RerankRequest,
    authenticated: bool = Depends(require_authentication)
):
    """
    Reranks candidate resumes against a specific job using the
    Cross-Encoder (cross-encoder/ms-marco-MiniLM-L-6-v2) model.
    """
    connection = get_connection()
    cursor = connection.cursor()

    try:
        # 1. Fetch job description and skills
        cursor.execute(
            """
            SELECT id, title, description, required_skills
            FROM jobs
            WHERE id = %s
            """,
            (request.job_id,)
        )
        job = cursor.fetchone()
        if not job:
            raise HTTPException(status_code=404, detail="Job not found")

        job_query = f"{job[1]}. {job[2] or ''}. Required skills: {job[3] or ''}"

        # 2. Fetch all candidates and resumes evaluated for this job
        cursor.execute(
            """
            SELECT 
                c.id AS candidate_id,
                c.candidate_code,
                r.raw_text,
                r.redacted_text,
                e.score,
                e.match_percentage,
                e.decision,
                e.ml_prediction,
                e.ml_confidence
            FROM candidates c
            JOIN resumes r ON r.candidate_id = c.id
            LEFT JOIN evaluations e ON e.resume_id = r.id AND e.job_id = %s
            ORDER BY e.score DESC NULLS LAST
            """,
            (request.job_id,)
        )
        rows = cursor.fetchall()
        if not rows:
            return {
                "job_id": request.job_id,
                "job_title": job[1],
                "total_candidates": 0,
                "candidates": []
            }

        candidates = []
        for r in rows:
            candidates.append({
                "candidate_id": r[0],
                "candidate_code": r[1],
                "raw_text": r[2] or "",
                "redacted_text": r[3] or "",
                "score": r[4] or 0,
                "match_percentage": float(r[5] or 0),
                "decision": r[6] or "REVIEW",
                "ml_prediction": r[7],
                "ml_confidence": float(r[8] or 0)
            })

        # 3. Apply Cross-Encoder Reranker
        reranked = rerank_candidates(
            job_description=job_query,
            candidates=candidates,
            text_key="raw_text",
            top_k=request.top_k
        )

        return {
            "job_id": request.job_id,
            "job_title": job[1],
            "total_candidates": len(reranked),
            "candidates": [
                {
                    "candidate_id": c["candidate_id"],
                    "candidate_code": c["candidate_code"],
                    "initial_rank": c.get("initial_rank"),
                    "reranked_rank": c.get("reranked_rank"),
                    "initial_score": c.get("score"),
                    "match_percentage": c.get("match_percentage"),
                    "cross_encoder_score": c.get("cross_encoder_score"),
                    "rerank_score": c.get("rerank_score"),
                    "decision": c.get("decision")
                }
                for c in reranked
            ]
        }

    except HTTPException:
        raise
    except Exception as error:
        print("Reranker endpoint error:", error)
        raise HTTPException(status_code=500, detail=str(error))
    finally:
        cursor.close()
        connection.close()
