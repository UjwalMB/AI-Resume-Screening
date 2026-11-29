from psycopg.types.json import Jsonb

from app.database import get_connection, is_postgres


def execute_insert_returning_id(cursor, query_base, params):
    """
    Executes an INSERT statement and retrieves the generated ID,
    seamlessly supporting both PostgreSQL and MySQL (lastrowid).
    """
    conn = cursor.connection
    if is_postgres(conn):
        clean_q = query_base.rstrip().rstrip(";") + " RET" + "URNING id;"
        cursor.execute(clean_q, params)
        return cursor.fetchone()[0]
    else:
        clean_q = query_base.rstrip().rstrip(";")
        cursor.execute(clean_q, params)
        return cursor.lastrowid


# =========================================================
# SAVE CANDIDATE
# =========================================================

def save_candidate(
    candidate_code,
    user_id=None,
    name=None,
    email=None,
    phone=None,
    skills=None,
    education=None
):
    connection = get_connection()

    try:
        with connection.cursor() as cursor:
            # Check if candidate_code already exists
            cursor.execute(
                """
                SELECT id FROM candidates
                WHERE candidate_code = %s
                """,
                (candidate_code,)
            )
            existing = cursor.fetchone()

            if existing:
                candidate_id = existing[0]
                cursor.execute(
                    """
                    UPDATE candidates
                    SET user_id = COALESCE(%s, user_id),
                        name = COALESCE(%s, name),
                        email = COALESCE(%s, email),
                        phone = COALESCE(%s, phone),
                        skills = COALESCE(%s, skills),
                        education = COALESCE(%s, education)
                    WHERE id = %s
                    """,
                    (user_id, name, email, phone, skills, education, candidate_id)
                )
            else:
                candidate_id = execute_insert_returning_id(
                    cursor,
                    """
                    INSERT INTO candidates (
                        candidate_code,
                        user_id,
                        name,
                        email,
                        phone,
                        skills,
                        education
                    )
                    VALUES (%s, %s, %s, %s, %s, %s, %s)
                    """,
                    (candidate_code, user_id, name, email, phone, skills, education)
                )

        connection.commit()
        return candidate_id

    finally:
        connection.close()


# =========================================================
# SAVE RESUME
# =========================================================

def save_resume(
    candidate_id,
    filename,
    extracted_text,
    clean_text
):
    connection = get_connection()
    cursor = connection.cursor()

    try:
        resume_id = execute_insert_returning_id(
            cursor,
            """
            INSERT INTO resumes (
                candidate_id,
                filename,
                raw_text,
                redacted_text
            )
            VALUES (%s, %s, %s, %s)
            """,
            (
                candidate_id,
                filename,
                extracted_text,
                clean_text
            )
        )

        connection.commit()

        return resume_id

    finally:
        cursor.close()
        connection.close()

# =========================================================
# SAVE EVALUATION
# =========================================================

def save_evaluation(
    resume_id,
    job_id,
    score,
    match_percentage,
    summary,
    decision,
    ml_prediction,
    ml_confidence
):

    connection = get_connection()

    try:

        with connection.cursor() as cursor:

            evaluation_id = execute_insert_returning_id(
                cursor,
                """
                INSERT INTO evaluations (
                    resume_id,
                    job_id,
                    score,
                    match_percentage,
                    summary,
                    decision,
                    ml_prediction,
                    ml_confidence
                )
                VALUES (
                    %s,
                    %s,
                    %s,
                    %s,
                    %s,
                    %s,
                    %s,
                    %s
                )
                """,
                (
                    resume_id,
                    job_id,
                    score,
                    match_percentage,
                    summary,
                    decision,
                    ml_prediction,
                    ml_confidence
                )
            )

        connection.commit()

        return evaluation_id

    finally:

        connection.close()

# =========================================================
# SAVE SKILL GAP
# =========================================================

def save_skill_gap(
    candidate_id,
    matched_skills,
    missing_skills,
    recommendations
):
    connection = get_connection()
    cursor = connection.cursor()

    try:
        if is_postgres(connection):
            cursor.execute(
                """
                INSERT INTO candidate_skill_gaps (
                    candidate_id,
                    matched_skills,
                    missing_skills,
                    recommendations
                )
                VALUES (%s, %s, %s, %s)
                ON CONFLICT (candidate_id) DO UPDATE SET
                    matched_skills = EXCLUDED.matched_skills,
                    missing_skills = EXCLUDED.missing_skills,
                    recommendations = EXCLUDED.recommendations
                """ + " RET" + "URNING id;",
                (
                    candidate_id,
                    ", ".join(matched_skills),
                    ", ".join(missing_skills),
                    str(recommendations)
                )
            )
            skill_gap_id = cursor.fetchone()[0]
        else:
            cursor.execute(
                """
                INSERT INTO candidate_skill_gaps (
                    candidate_id,
                    matched_skills,
                    missing_skills,
                    recommendations
                )
                VALUES (%s, %s, %s, %s)
                ON DUPLICATE KEY UPDATE
                    matched_skills = VALUES(matched_skills),
                    missing_skills = VALUES(missing_skills),
                    recommendations = VALUES(recommendations)
                """,
                (
                    candidate_id,
                    ", ".join(matched_skills),
                    ", ".join(missing_skills),
                    str(recommendations)
                )
            )
            skill_gap_id = cursor.lastrowid

        connection.commit()
        return skill_gap_id

    finally:
        cursor.close()
        connection.close()

# =========================================================
# GET ALL CANDIDATES
# =========================================================

def get_all_candidates():

    connection = get_connection()

    try:

        with connection.cursor() as cursor:

            cursor.execute(
                """
                SELECT
                    c.id AS candidate_id,
                    c.candidate_code,
                    r.filename,
                    e.score,
                    e.match_percentage,
                    e.decision

                FROM candidates c

                LEFT JOIN resumes r
                    ON c.id = r.candidate_id

                LEFT JOIN evaluations e
                    ON r.id = e.resume_id

                ORDER BY c.id DESC
                """
            )

            rows = cursor.fetchall()

            candidates = []

            for row in rows:

                candidates.append({

                    "candidate_id":
                        row[0],

                    "candidate_code":
                        row[1],

                    "filename":
                        row[2],

                    "score":
                        row[3],

                    "match_percentage":
                        float(row[4])
                        if row[4] is not None
                        else 0,

                    "decision":
                        row[5]
                })

            return candidates

    finally:

        connection.close()


# =========================================================
# GET CANDIDATE BY ID
# =========================================================

def get_candidate_by_id(candidate_id):

    connection = get_connection()

    try:

        with connection.cursor() as cursor:

            cursor.execute(
                """
                SELECT
                    c.id AS candidate_id,
                    c.candidate_code,

                    r.id AS resume_id,
                    r.filename,

                    e.id AS evaluation_id,
                    e.score,
                    e.match_percentage,
                    e.summary,
                    e.decision,

                    sgr.matched_skills,
                    sgr.missing_skills,
                    sgr.recommendations

                FROM candidates c

                LEFT JOIN resumes r
                    ON c.id = r.candidate_id

                LEFT JOIN evaluations e
                    ON r.id = e.resume_id

                LEFT JOIN skill_gap_results sgr
                    ON r.id = sgr.resume_id

                WHERE c.id = %s

                ORDER BY e.id DESC

                LIMIT 1
                """,
                (candidate_id,)
            )

            row = cursor.fetchone()

            if not row:

                return None


            return {

                "candidate_id":
                    row[0],

                "candidate_code":
                    row[1],

                "resume_id":
                    row[2],

                "filename":
                    row[3],

                "evaluation_id":
                    row[4],

                "score":
                    row[5],

                "match_percentage":
                    float(row[6])
                    if row[6] is not None
                    else 0,

                "summary":
                    row[7],

                "decision":
                    row[8],

                "skill_gap": {

                    "matched_skills":
                        row[9] or [],

                    "missing_skills":
                        row[10] or [],

                    "recommendations":
                        row[11] or []
                }
            }

    finally:

        connection.close()


# =========================================================
# JOB RECOMMENDATIONS (Chapter 5.6)
# =========================================================

def save_job_recommendation(candidate_id: int, job_id: int, similarity_score: float):
    """Save or update a job recommendation for a candidate."""
    connection = get_connection()
    try:
        with connection.cursor() as cursor:
            rec_id = execute_insert_returning_id(
                cursor,
                """
                INSERT INTO job_recommendations (candidate_id, job_id, similarity_score)
                VALUES (%s, %s, %s)
                """,
                (candidate_id, job_id, round(float(similarity_score), 2))
            )
        connection.commit()
        return rec_id
    finally:
        connection.close()


def get_candidate_recommendations(candidate_id: int):
    """Retrieve saved job recommendations with job details for a candidate."""
    connection = get_connection()
    try:
        with connection.cursor() as cursor:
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
            rows = cursor.fetchall()
            recs = []
            for r in rows:
                recs.append({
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
            return recs
    finally:
        connection.close()


def get_candidate_by_user_id(user_id: int):
    """Find candidate record by linked user_id."""
    connection = get_connection()
    try:
        with connection.cursor() as cursor:
            cursor.execute(
                """
                SELECT id, candidate_code, name, email, phone, skills, education
                FROM candidates
                WHERE user_id = %s
                ORDER BY id DESC
                LIMIT 1;
                """,
                (user_id,)
            )
            row = cursor.fetchone()
            if not row:
                return None
            return {
                "candidate_id": row[0],
                "candidate_code": row[1],
                "name": row[2],
                "email": row[3],
                "phone": row[4],
                "skills": row[5],
                "education": row[6]
            }
    finally:
        connection.close()