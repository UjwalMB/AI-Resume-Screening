from fastapi import APIRouter, Depends
from app.database import get_connection
from app.auth import require_authentication


router = APIRouter(
    prefix="/dashboard",
    tags=["Dashboard"]
)


# =========================================================
# GET DASHBOARD STATISTICS
# =========================================================

@router.get("/stats")
def get_dashboard_stats(
    authenticated: bool = Depends(require_authentication)
):

    connection = get_connection()
    cursor = connection.cursor()

    try:

        cursor.execute(
            """
            SELECT
                COUNT(*) AS total_candidates,

                COUNT(CASE WHEN decision = 'SHORTLIST' THEN 1 END) AS shortlisted,

                COUNT(CASE WHEN decision = 'REJECT' THEN 1 END) AS rejected,

                COUNT(CASE WHEN decision = 'REVIEW' THEN 1 END) AS review,

                COALESCE(
                    ROUND(AVG(match_percentage), 2),
                    0
                ) AS average_match_percentage

            FROM evaluations;
            """
        )

        row = cursor.fetchone()

        return {
            "total_candidates": row[0],
            "shortlisted": row[1],
            "rejected": row[2],
            "review": row[3],
            "average_match_percentage": float(row[4])
        }

    finally:

        cursor.close()
        connection.close()