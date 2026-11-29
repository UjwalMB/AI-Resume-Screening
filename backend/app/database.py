import os
from dotenv import load_dotenv

# --------------------------------------------------
# Load environment variables from backend/.env
# --------------------------------------------------

load_dotenv()

# --------------------------------------------------
# Database configuration (PostgreSQL default)
# --------------------------------------------------

DATABASE_URL = os.getenv(
    "DATABASE_URL",
    "dbname=resume_screening user=ujwal password=password host=localhost port=5432"
)

DB_TYPE = os.getenv("DB_TYPE", "postgres").lower()

MYSQL_HOST = os.getenv("MYSQL_HOST", "localhost")
MYSQL_PORT = int(os.getenv("MYSQL_PORT", "3306"))
MYSQL_USER = os.getenv("MYSQL_USER", "root")
MYSQL_PASSWORD = os.getenv("MYSQL_PASSWORD", "password")
MYSQL_DATABASE = os.getenv("MYSQL_DATABASE", "resume_screening")

try:
    import pymysql
except ImportError:
    pymysql = None


def is_postgres(conn) -> bool:
    """Check if the active connection is a psycopg/PostgreSQL connection."""
    return "psycopg" in type(conn).__module__


# --------------------------------------------------
# Create database connection
# --------------------------------------------------

def get_connection(database: str = None):
    """
    Establish a connection to the database.
    Defaults to PostgreSQL (psycopg). If DB_TYPE=mysql or MYSQL_HOST is explicitly
    provided and DATABASE_URL is not set, connects via PyMySQL.
    """
    if DB_TYPE == "mysql" or (os.getenv("MYSQL_HOST") and not os.getenv("DATABASE_URL")):
        import pymysql
        mysql_host = os.getenv("MYSQL_HOST", "localhost")
        mysql_port = int(os.getenv("MYSQL_PORT", "3306"))
        mysql_user = os.getenv("MYSQL_USER", "root")
        mysql_password = os.getenv("MYSQL_PASSWORD", "password")
        target_db = os.getenv("MYSQL_DATABASE", "resume_screening") if database is None else (database if database else None)
        return pymysql.connect(
            host=mysql_host,
            port=mysql_port,
            user=mysql_user,
            password=mysql_password,
            database=target_db,
            charset="utf8mb4",
            autocommit=False
        )
    else:
        import psycopg
        return psycopg.connect(DATABASE_URL)


# --------------------------------------------------
# Test database connection
# --------------------------------------------------

def test_connection():
    try:
        connection = get_connection()
        db_name = "PostgreSQL" if is_postgres(connection) else "MySQL"
        print(f"{db_name} Database connected successfully!")
        connection.close()
    except Exception as e:
        print("Database connection failed!")
        print(f"Error: {e}")


# --------------------------------------------------
# Run directly
# --------------------------------------------------

if __name__ == "__main__":
    test_connection()
