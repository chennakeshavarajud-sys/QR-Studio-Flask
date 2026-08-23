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
    """Create and return a SQLite connection."""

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
    """Create all required database tables."""

    connection = get_connection()

    cursor = connection.cursor()

    # Existing QR history table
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

    # Dynamic QR table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS dynamic_qr (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            identity TEXT UNIQUE NOT NULL,
            qr_code_id INTEGER,
            destination TEXT NOT NULL,
            status TEXT NOT NULL DEFAULT 'active',
            scan_count INTEGER NOT NULL DEFAULT 0,
            created_at TEXT NOT NULL,
            updated_at TEXT NOT NULL,
            FOREIGN KEY (qr_code_id)
                REFERENCES qr_codes(id)
                ON DELETE SET NULL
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
    """Save a generated QR code."""

    connection = get_connection()

    cursor = connection.cursor()

    created_at = datetime.now().strftime(
        "%Y-%m-%d %H:%M:%S"
    )

    cursor.execute(
        """
        INSERT INTO qr_codes
        (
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
    """Return QR history."""

    connection = get_connection()

    cursor = connection.cursor()

    if search:

        search_value = f"%{search}%"

        cursor.execute(
            """
            SELECT
                q.*,
                d.identity AS dynamic_identity,
                d.destination AS dynamic_destination,
                d.status AS dynamic_status,
                d.scan_count AS dynamic_scan_count
            FROM qr_codes q
            LEFT JOIN dynamic_qr d
                ON q.id = d.qr_code_id
            WHERE q.label LIKE ?
               OR q.qr_type LIKE ?
               OR q.content LIKE ?
               OR d.identity LIKE ?
            ORDER BY q.id DESC
            """,
            (
                search_value,
                search_value,
                search_value,
                search_value
            )
        )

    else:

        cursor.execute(
            """
            SELECT
                q.*,
                d.identity AS dynamic_identity,
                d.destination AS dynamic_destination,
                d.status AS dynamic_status,
                d.scan_count AS dynamic_scan_count
            FROM qr_codes q
            LEFT JOIN dynamic_qr d
                ON q.id = d.qr_code_id
            ORDER BY q.id DESC
            """
        )

    rows = cursor.fetchall()

    connection.close()

    return rows


def get_qr_by_id(qr_id):
    """Return one QR record."""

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
    """Delete QR history record."""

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

        # Remove associated dynamic QR
        cursor.execute(
            """
            DELETE FROM dynamic_qr
            WHERE qr_code_id = ?
            """,
            (qr_id,)
        )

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
    """Delete all QR history."""

    connection = get_connection()

    cursor = connection.cursor()

    cursor.execute(
        "DELETE FROM dynamic_qr"
    )

    cursor.execute(
        "DELETE FROM qr_codes"
    )

    connection.commit()

    connection.close()


# =========================================================
# DYNAMIC QR FUNCTIONS
# =========================================================

def add_dynamic_qr(
    identity,
    qr_code_id,
    destination
):
    """Create a dynamic QR identity."""

    connection = get_connection()

    cursor = connection.cursor()

    now = datetime.now().strftime(
        "%Y-%m-%d %H:%M:%S"
    )

    cursor.execute(
        """
        INSERT INTO dynamic_qr
        (
            identity,
            qr_code_id,
            destination,
            status,
            scan_count,
            created_at,
            updated_at
        )
        VALUES (?, ?, ?, 'active', 0, ?, ?)
        """,
        (
            identity,
            qr_code_id,
            destination,
            now,
            now
        )
    )

    connection.commit()

    new_id = cursor.lastrowid

    connection.close()

    return new_id


def get_dynamic_qr(identity):
    """Find a dynamic QR by identity."""

    connection = get_connection()

    cursor = connection.cursor()

    cursor.execute(
        """
        SELECT
            d.*,
            q.filename,
            q.label,
            q.qr_type
        FROM dynamic_qr d
        LEFT JOIN qr_codes q
            ON d.qr_code_id = q.id
        WHERE d.identity = ?
        """,
        (identity,)
    )

    row = cursor.fetchone()

    connection.close()

    return row


def increment_scan_count(identity):
    """Increase scan count by one."""

    connection = get_connection()

    cursor = connection.cursor()

    now = datetime.now().strftime(
        "%Y-%m-%d %H:%M:%S"
    )

    cursor.execute(
        """
        UPDATE dynamic_qr
        SET
            scan_count = scan_count + 1,
            updated_at = ?
        WHERE identity = ?
        """,
        (
            now,
            identity
        )
    )

    connection.commit()

    connection.close()


def update_dynamic_destination(
    identity,
    destination
):
    """Change dynamic QR destination."""

    connection = get_connection()

    cursor = connection.cursor()

    now = datetime.now().strftime(
        "%Y-%m-%d %H:%M:%S"
    )

    cursor.execute(
        """
        UPDATE dynamic_qr
        SET
            destination = ?,
            updated_at = ?
        WHERE identity = ?
        """,
        (
            destination,
            now,
            identity
        )
    )

    connection.commit()

    changed = cursor.rowcount > 0

    connection.close()

    return changed


def update_dynamic_status(
    identity,
    status
):
    """Activate or pause a dynamic QR."""

    connection = get_connection()

    cursor = connection.cursor()

    now = datetime.now().strftime(
        "%Y-%m-%d %H:%M:%S"
    )

    cursor.execute(
        """
        UPDATE dynamic_qr
        SET
            status = ?,
            updated_at = ?
        WHERE identity = ?
        """,
        (
            status,
            now,
            identity
        )
    )

    connection.commit()

    changed = cursor.rowcount > 0

    connection.close()

    return changed


def get_all_dynamic_qrs():
    """Return all dynamic QR records."""

    connection = get_connection()

    cursor = connection.cursor()

    cursor.execute(
        """
        SELECT
            d.*,
            q.filename,
            q.label,
            q.qr_type
        FROM dynamic_qr d
        LEFT JOIN qr_codes q
            ON d.qr_code_id = q.id
        ORDER BY d.id DESC
        """
    )

    rows = cursor.fetchall()

    connection.close()

    return rows
# =========================================================
# ANALYTICS
# =========================================================

def init_analytics_table():
    """Create the scan analytics table."""

    connection = get_connection()

    cursor = connection.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS qr_scans (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            identity TEXT NOT NULL,
            scanned_at TEXT NOT NULL,
            ip_address TEXT,
            user_agent TEXT,
            device_type TEXT,
            browser TEXT,
            operating_system TEXT,
            referrer TEXT
        )
    """)

    connection.commit()

    connection.close()


def record_scan(
    identity,
    ip_address,
    user_agent,
    device_type,
    browser,
    operating_system,
    referrer
):
    """Save one QR scan event."""

    connection = get_connection()

    cursor = connection.cursor()

    scanned_at = datetime.now().strftime(
        "%Y-%m-%d %H:%M:%S"
    )

    cursor.execute(
        """
        INSERT INTO qr_scans
        (
            identity,
            scanned_at,
            ip_address,
            user_agent,
            device_type,
            browser,
            operating_system,
            referrer
        )
        VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        """,
        (
            identity,
            scanned_at,
            ip_address,
            user_agent,
            device_type,
            browser,
            operating_system,
            referrer
        )
    )

    connection.commit()

    connection.close()


def get_scan_count(identity):
    """Get total scan count."""

    connection = get_connection()

    cursor = connection.cursor()

    cursor.execute(
        """
        SELECT COUNT(*) AS total
        FROM qr_scans
        WHERE identity = ?
        """,
        (identity,)
    )

    row = cursor.fetchone()

    connection.close()

    return row["total"]


def get_today_scan_count(identity):
    """Get today's scan count."""

    connection = get_connection()

    cursor = connection.cursor()

    today = datetime.now().strftime(
        "%Y-%m-%d"
    )

    cursor.execute(
        """
        SELECT COUNT(*) AS total
        FROM qr_scans
        WHERE identity = ?
        AND scanned_at LIKE ?
        """,
        (
            identity,
            today + "%"
        )
    )

    row = cursor.fetchone()

    connection.close()

    return row["total"]


def get_recent_scans(
    identity,
    limit=10
):
    """Get recent scan activity."""

    connection = get_connection()

    cursor = connection.cursor()

    cursor.execute(
        """
        SELECT
            id,
            scanned_at,
            device_type,
            browser,
            operating_system,
            referrer
        FROM qr_scans
        WHERE identity = ?
        ORDER BY id DESC
        LIMIT ?
        """,
        (
            identity,
            limit
        )
    )

    rows = cursor.fetchall()

    connection.close()

    return rows


def get_device_statistics(identity):
    """Get device distribution."""

    connection = get_connection()

    cursor = connection.cursor()

    cursor.execute(
        """
        SELECT
            device_type,
            COUNT(*) AS total
        FROM qr_scans
        WHERE identity = ?
        GROUP BY device_type
        ORDER BY total DESC
        """,
        (identity,)
    )

    rows = cursor.fetchall()

    connection.close()

    return rows


def get_browser_statistics(identity):
    """Get browser distribution."""

    connection = get_connection()

    cursor = connection.cursor()

    cursor.execute(
        """
        SELECT
            browser,
            COUNT(*) AS total
        FROM qr_scans
        WHERE identity = ?
        GROUP BY browser
        ORDER BY total DESC
        """,
        (identity,)
    )

    rows = cursor.fetchall()

    connection.close()

    return rows


def get_os_statistics(identity):
    """Get operating-system distribution."""

    connection = get_connection()

    cursor = connection.cursor()

    cursor.execute(
        """
        SELECT
            operating_system,
            COUNT(*) AS total
        FROM qr_scans
        WHERE identity = ?
        GROUP BY operating_system
        ORDER BY total DESC
        """,
        (identity,)
    )

    rows = cursor.fetchall()

    connection.close()

    return rows


def get_daily_statistics(
    identity,
    days=7
):
    """Get scan counts for recent days."""

    connection = get_connection()

    cursor = connection.cursor()

    cursor.execute(
        """
        SELECT
            substr(scanned_at, 1, 10) AS scan_date,
            COUNT(*) AS total
        FROM qr_scans
        WHERE identity = ?
        GROUP BY scan_date
        ORDER BY scan_date DESC
        LIMIT ?
        """,
        (
            identity,
            days
        )
    )

    rows = cursor.fetchall()

    connection.close()

    return rows
# =========================================================
# QR EXPIRY
# =========================================================

def add_expiry_column():
    """
    Add expiry date support to dynamic QR codes.
    """

    connection = get_connection()
    cursor = connection.cursor()

    try:

        cursor.execute("""
            ALTER TABLE dynamic_qr
            ADD COLUMN expires_at TEXT
        """)

        connection.commit()

    except Exception:

        # Column already exists
        pass

    connection.close()


def update_qr_expiry(identity, expires_at):
    """
    Update the expiry date of a QR.
    """

    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute(
        """
        UPDATE dynamic_qr
        SET expires_at = ?
        WHERE identity = ?
        """,
        (
            expires_at,
            identity
        )
    )

    connection.commit()
    connection.close()


def get_qr_expiry(identity):
    """
    Get QR expiry date.
    """

    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute(
        """
        SELECT expires_at
        FROM dynamic_qr
        WHERE identity = ?
        """,
        (identity,)
    )

    row = cursor.fetchone()

    connection.close()

    if row:
        return row["expires_at"]

    return None