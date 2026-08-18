import os
import sqlite3
from datetime import datetime


BASE_DIR = os.path.dirname(
    os.path.dirname(os.path.abspath(__file__))
)

DATABASE_FOLDER = os.path.join(
    BASE_DIR,
    "database"
)

DATABASE_PATH = os.path.join(
    DATABASE_FOLDER,
    "qr_nexus.db"
)


def get_connection():
    """
    Create and return a SQLite database connection.
    """

    os.makedirs(
        DATABASE_FOLDER,
        exist_ok=True
    )

    connection = sqlite3.connect(
        DATABASE_PATH
    )

    connection.row_factory = sqlite3.Row

    return connection


def init_database():
    """
    Create required database tables.
    """

    connection = get_connection()

    cursor = connection.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS qr_codes (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            qr_type TEXT NOT NULL,
            label TEXT NOT NULL,
            content TEXT NOT NULL,
            filename TEXT NOT NULL,
            created_at TEXT NOT NULL
        )
    """)

    connection.commit()

    connection.close()


def add_qr_code(
    qr_type,
    label,
    content,
    filename
):
    """
    Save a generated QR code.
    """

    connection = get_connection()

    cursor = connection.cursor()

    created_at = datetime.now().strftime(
        "%Y-%m-%d %H:%M:%S"
    )

    cursor.execute(
        """
        INSERT INTO qr_codes (
            qr_type,
            label,
            content,
            filename,
            created_at
        )
        VALUES (?, ?, ?, ?, ?)
        """,
        (
            qr_type,
            label,
            content,
            filename,
            created_at
        )
    )

    connection.commit()

    new_id = cursor.lastrowid

    connection.close()

    return new_id


def get_all_qr_codes(search=""):
    """
    Return QR history.

    If search text is provided,
    search by label, type or content.
    """

    connection = get_connection()

    cursor = connection.cursor()

    if search:

        search_value = f"%{search}%"

        cursor.execute(
            """
            SELECT *
            FROM qr_codes
            WHERE label LIKE ?
               OR qr_type LIKE ?
               OR content LIKE ?
            ORDER BY id DESC
            """,
            (
                search_value,
                search_value,
                search_value
            )
        )

    else:

        cursor.execute(
            """
            SELECT *
            FROM qr_codes
            ORDER BY id DESC
            """
        )

    rows = cursor.fetchall()

    connection.close()

    return rows


def get_qr_by_id(qr_id):
    """
    Return one QR record.
    """

    connection = get_connection()

    cursor = connection.cursor()

    cursor.execute(
        """
        SELECT *
        FROM qr_codes
        WHERE id = ?
        """,
        (qr_id,)
    )

    row = cursor.fetchone()

    connection.close()

    return row


def delete_qr_code(qr_id):
    """
    Delete one QR record and return its filename.
    """

    connection = get_connection()

    cursor = connection.cursor()

    cursor.execute(
        """
        SELECT filename
        FROM qr_codes
        WHERE id = ?
        """,
        (qr_id,)
    )

    row = cursor.fetchone()

    if row:

        cursor.execute(
            """
            DELETE FROM qr_codes
            WHERE id = ?
            """,
            (qr_id,)
        )

        connection.commit()

    connection.close()

    if row:
        return row["filename"]

    return None


def clear_all_qr_codes():
    """
    Delete all QR records.
    """

    connection = get_connection()

    cursor = connection.cursor()

    cursor.execute(
        "DELETE FROM qr_codes"
    )

    connection.commit()

    connection.close()