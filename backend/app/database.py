import os
import pymysql
from dotenv import load_dotenv


# --------------------------------------------------
# Load environment variables from backend/.env
# --------------------------------------------------

load_dotenv()


# --------------------------------------------------
# Database configuration (MySQL 8.0)
# --------------------------------------------------

MYSQL_HOST = os.getenv("MYSQL_HOST", os.getenv("DB_HOST", "localhost"))
MYSQL_PORT = int(os.getenv("MYSQL_PORT", os.getenv("DB_PORT", "3306")))
MYSQL_USER = os.getenv("MYSQL_USER", os.getenv("DB_USER", "root"))
MYSQL_PASSWORD = os.getenv("MYSQL_PASSWORD", os.getenv("DB_PASSWORD", "password"))
MYSQL_DATABASE = os.getenv("MYSQL_DATABASE", os.getenv("DB_NAME", "resume_screening"))


# --------------------------------------------------
# Create database connection
# --------------------------------------------------

def get_connection(database: str = None):
    """
    Establish a connection to the MySQL database.
    If database is not specified, uses MYSQL_DATABASE.
    Pass database="" or database=False to connect to MySQL server root without selecting a DB.
    """
    target_db = MYSQL_DATABASE if database is None else (database if database else None)
    return pymysql.connect(
        host=MYSQL_HOST,
        port=MYSQL_PORT,
        user=MYSQL_USER,
        password=MYSQL_PASSWORD,
        database=target_db,
        charset="utf8mb4",
        autocommit=False
    )


# --------------------------------------------------
# Test database connection
# --------------------------------------------------

def test_connection():
    try:
        connection = get_connection()
        print("MySQL Database connected successfully!")
        connection.close()
    except Exception as e:
        print("MySQL Database connection failed!")
        print(f"Error: {e}")


# --------------------------------------------------
# Run directly
# --------------------------------------------------

if __name__ == "__main__":
    test_connection()
