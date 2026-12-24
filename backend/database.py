
import sqlite3
from pathlib import Path

# Store the database in the ResearchLens project root.
DATABASE_PATH = Path(__file__).resolve().parent.parent / "researchlens.db"


def get_connection():
    connection = sqlite3.connect(DATABASE_PATH)
    connection.row_factory = sqlite3.Row
    return connection


def create_users_table():
    connection = get_connection()

    try:
        connection.execute("""
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                email TEXT NOT NULL UNIQUE,
                password_hash TEXT NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)

        connection.commit()
        print("Users table is ready!")

    finally:
        connection.close()


def create_user(email, password_hash):
    connection = get_connection()

    try:
        cursor = connection.execute(
            """
            INSERT INTO users (email, password_hash)
            VALUES (?, ?)
            """,
            (email.strip().lower(), password_hash)
        )

        connection.commit()

        return get_user_by_id(cursor.lastrowid)

    except sqlite3.IntegrityError:
        return None

    finally:
        connection.close()


def get_user_by_email(email):
    connection = get_connection()

    try:
        row = connection.execute(
            "SELECT * FROM users WHERE email = ?",
            (email.strip().lower(),)
        ).fetchone()

        return dict(row) if row else None

    finally:
        connection.close()


def get_user_by_id(user_id):
    connection = get_connection()

    try:
        row = connection.execute(
            "SELECT * FROM users WHERE id = ?",
            (user_id,)
        ).fetchone()

        return dict(row) if row else None

    finally:
        connection.close()
