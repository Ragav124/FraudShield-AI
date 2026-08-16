import sqlite3
from datetime import datetime


# =========================================================
# FRAUDSHIELD AI
# DATABASE MODULE
# =========================================================

DATABASE_NAME = "fraudshield.db"


# =========================================================
# DATABASE CONNECTION
# =========================================================

def get_db_connection():
    """
    Create and return a connection to the SQLite database.
    """

    connection = sqlite3.connect(DATABASE_NAME)

    connection.row_factory = sqlite3.Row

    return connection


# =========================================================
# INITIALIZE DATABASE
# =========================================================

def init_database():
    """
    Create all required tables.
    """

    connection = get_db_connection()

    cursor = connection.cursor()


    # =====================================================
    # USERS TABLE
    # =====================================================

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS users (

            id INTEGER PRIMARY KEY AUTOINCREMENT,

            username TEXT UNIQUE NOT NULL,

            password TEXT NOT NULL,

            email TEXT,

            created_at TEXT NOT NULL

        )
    """)


    # =====================================================
    # TRANSACTIONS TABLE
    # =====================================================

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS transactions (

            id INTEGER PRIMARY KEY AUTOINCREMENT,

            transaction_id TEXT UNIQUE NOT NULL,

            customer_name TEXT NOT NULL,

            amount REAL NOT NULL,

            transaction_type TEXT,

            location TEXT,

            transaction_time TEXT,

            device TEXT,

            previous_transactions INTEGER DEFAULT 0,

            account_age INTEGER DEFAULT 0,

            transaction_frequency INTEGER DEFAULT 0,

            international TEXT,

            risk_score INTEGER DEFAULT 0,

            risk_level TEXT,

            prediction TEXT,

            reasons TEXT,

            created_at TEXT NOT NULL

        )
    """)


    # =====================================================
    # FRAUD ALERTS TABLE
    # =====================================================

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS fraud_alerts (

            id INTEGER PRIMARY KEY AUTOINCREMENT,

            transaction_id TEXT NOT NULL,

            alert_type TEXT NOT NULL,

            message TEXT NOT NULL,

            severity TEXT NOT NULL,

            is_read INTEGER DEFAULT 0,

            created_at TEXT NOT NULL

        )
    """)


    # =====================================================
    # DEFAULT ADMIN USER
    # =====================================================

    cursor.execute("""
        SELECT id
        FROM users
        WHERE username = ?
    """, ("admin",))


    existing_user = cursor.fetchone()


    if existing_user is None:

        cursor.execute("""
            INSERT INTO users
            (
                username,
                password,
                email,
                created_at
            )

            VALUES (?, ?, ?, ?)
        """, (

            "admin",

            "admin123",

            "admin@fraudshield.ai",

            datetime.now().strftime(
                "%Y-%m-%d %H:%M:%S"
            )

        ))


    connection.commit()

    connection.close()


# =========================================================
# SAVE TRANSACTION
# =========================================================

def save_transaction(
    transaction_id,
    customer_name,
    amount,
    transaction_type,
    location,
    transaction_time,
    device,
    previous_transactions,
    account_age,
    transaction_frequency,
    international,
    risk_score,
    risk_level,
    prediction,
    reasons
):

    connection = get_db_connection()

    cursor = connection.cursor()


    cursor.execute("""
        INSERT INTO transactions
        (
            transaction_id,
            customer_name,
            amount,
            transaction_type,
            location,
            transaction_time,
            device,
            previous_transactions,
            account_age,
            transaction_frequency,
            international,
            risk_score,
            risk_level,
            prediction,
            reasons,
            created_at
        )

        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    """, (

        transaction_id,

        customer_name,

        amount,

        transaction_type,

        location,

        transaction_time,

        device,

        previous_transactions,

        account_age,

        transaction_frequency,

        international,

        risk_score,

        risk_level,

        prediction,

        reasons,

        datetime.now().strftime(
            "%Y-%m-%d %H:%M:%S"
        )

    ))


    connection.commit()

    connection.close()


# =========================================================
# GET ALL TRANSACTIONS
# =========================================================

def get_all_transactions():

    connection = get_db_connection()

    cursor = connection.cursor()


    cursor.execute("""
        SELECT *
        FROM transactions
        ORDER BY id DESC
    """)


    transactions = cursor.fetchall()

    connection.close()


    return transactions


# =========================================================
# GET ONE TRANSACTION
# =========================================================

def get_transaction(transaction_id):

    connection = get_db_connection()

    cursor = connection.cursor()


    cursor.execute("""
        SELECT *
        FROM transactions
        WHERE transaction_id = ?
    """, (
        transaction_id,
    ))


    transaction = cursor.fetchone()

    connection.close()


    return transaction


# =========================================================
# DASHBOARD STATISTICS
# =========================================================

def get_dashboard_stats():

    connection = get_db_connection()

    cursor = connection.cursor()


    # -----------------------------------------------------
    # TOTAL
    # -----------------------------------------------------

    cursor.execute("""
        SELECT COUNT(*)
        FROM transactions
    """)

    total_transactions = cursor.fetchone()[0]


    # -----------------------------------------------------
    # FRAUD
    # -----------------------------------------------------

    cursor.execute("""
        SELECT COUNT(*)
        FROM transactions
        WHERE prediction = 'Fraud'
    """)

    fraud_transactions = cursor.fetchone()[0]


    # -----------------------------------------------------
    # SAFE
    # -----------------------------------------------------

    cursor.execute("""
        SELECT COUNT(*)
        FROM transactions
        WHERE prediction = 'Safe'
    """)

    safe_transactions = cursor.fetchone()[0]


    # -----------------------------------------------------
    # REVIEW
    # -----------------------------------------------------

    cursor.execute("""
        SELECT COUNT(*)
        FROM transactions
        WHERE prediction = 'Review'
    """)

    review_transactions = cursor.fetchone()[0]


    # -----------------------------------------------------
    # HIGH RISK
    # -----------------------------------------------------

    cursor.execute("""
        SELECT COUNT(*)
        FROM transactions
        WHERE risk_level = 'HIGH'
    """)

    high_risk_transactions = cursor.fetchone()[0]


    # -----------------------------------------------------
    # MEDIUM RISK
    # -----------------------------------------------------

    cursor.execute("""
        SELECT COUNT(*)
        FROM transactions
        WHERE risk_level = 'MEDIUM'
    """)

    medium_risk_transactions = cursor.fetchone()[0]


    # -----------------------------------------------------
    # LOW RISK
    # -----------------------------------------------------

    cursor.execute("""
        SELECT COUNT(*)
        FROM transactions
        WHERE risk_level = 'LOW'
    """)

    low_risk_transactions = cursor.fetchone()[0]


    # -----------------------------------------------------
    # AVERAGE RISK
    # -----------------------------------------------------

    cursor.execute("""
        SELECT AVG(risk_score)
        FROM transactions
    """)

    average_risk = cursor.fetchone()[0]


    if average_risk is None:

        average_risk = 0


    connection.close()


    # =====================================================
    # RETURN ALL VALUES
    # =====================================================

    return {

        "total": total_transactions,

        "fraud": fraud_transactions,

        "safe": safe_transactions,

        "review": review_transactions,

        "high_risk": high_risk_transactions,

        "medium_risk": medium_risk_transactions,

        "low_risk": low_risk_transactions,

        "average_risk": round(
            average_risk,
            2
        )

    }


# =========================================================
# SAVE FRAUD ALERT
# =========================================================

def save_fraud_alert(
    transaction_id,
    alert_type,
    message,
    severity
):

    connection = get_db_connection()

    cursor = connection.cursor()


    cursor.execute("""
        INSERT INTO fraud_alerts
        (
            transaction_id,
            alert_type,
            message,
            severity,
            is_read,
            created_at
        )

        VALUES (?, ?, ?, ?, ?, ?)
    """, (

        transaction_id,

        alert_type,

        message,

        severity,

        0,

        datetime.now().strftime(
            "%Y-%m-%d %H:%M:%S"
        )

    ))


    connection.commit()

    connection.close()


# =========================================================
# GET FRAUD ALERTS
# =========================================================

def get_fraud_alerts():

    connection = get_db_connection()

    cursor = connection.cursor()


    cursor.execute("""
        SELECT *
        FROM fraud_alerts
        ORDER BY id DESC
    """)


    alerts = cursor.fetchall()

    connection.close()


    return alerts


# =========================================================
# INITIALIZE DATABASE WHEN RUN DIRECTLY
# =========================================================

if __name__ == "__main__":

    init_database()

    print()
    print("==============================================")
    print("       FRAUDSHIELD AI DATABASE")
    print("==============================================")
    print()
    print("Database initialized successfully!")
    print()
    print("Database file:")
    print(DATABASE_NAME)
    print()
    print("Tables:")
    print("1. users")
    print("2. transactions")
    print("3. fraud_alerts")
    print()
    print("Dashboard statistics:")
    print("1. total")
    print("2. fraud")
    print("3. safe")
    print("4. review")
    print("5. high_risk")
    print("6. medium_risk")
    print("7. low_risk")
    print("8. average_risk")
    print()
    print("==============================================")