import sqlite3
from datetime import datetime


# =========================================================
# DATABASE CONFIGURATION
# =========================================================

DATABASE_NAME = "fraudshield.db"


# =========================================================
# DATABASE CONNECTION
# =========================================================

def get_connection():

    connection = sqlite3.connect(
        DATABASE_NAME
    )

    connection.row_factory = sqlite3.Row

    return connection


# =========================================================
# INITIALIZE DATABASE
# =========================================================

def init_database():

    connection = get_connection()
    cursor = connection.cursor()

    # =====================================================
    # USERS TABLE
    # =====================================================

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS users (

            id INTEGER PRIMARY KEY AUTOINCREMENT,

            username TEXT UNIQUE NOT NULL,

            email TEXT UNIQUE,

            password TEXT NOT NULL,

            created_at TEXT NOT NULL

        )
    """)

    # =====================================================
    # ADD EMAIL COLUMN TO OLD DATABASE
    # =====================================================

    cursor.execute("""
        PRAGMA table_info(users)
    """)

    columns = [
        column["name"]
        for column in cursor.fetchall()
    ]

    if "email" not in columns:

        cursor.execute("""
            ALTER TABLE users
            ADD COLUMN email TEXT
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

            previous_transactions INTEGER,

            account_age INTEGER,

            transaction_frequency REAL,

            international TEXT,

            risk_score REAL,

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

            transaction_id TEXT,

            alert_type TEXT,

            message TEXT,

            severity TEXT,

            created_at TEXT NOT NULL

        )
    """)

    connection.commit()
    connection.close()

    print("Database initialized successfully.")


# =========================================================
# USER SIGNUP
# =========================================================

def create_user(
    username,
    email,
    password
):

    connection = get_connection()
    cursor = connection.cursor()

    try:

        cursor.execute("""
            INSERT INTO users (
                username,
                email,
                password,
                created_at
            )

            VALUES (?, ?, ?, ?)
        """, (

            username,

            email,

            password,

            datetime.now().strftime(
                "%Y-%m-%d %H:%M:%S"
            )

        ))

        connection.commit()

        return True

    except sqlite3.IntegrityError:

        return False

    finally:

        connection.close()


# =========================================================
# USER LOGIN
# =========================================================

def verify_user(
    username,
    password
):

    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute("""
        SELECT *
        FROM users
        WHERE username = ?
        AND password = ?
    """, (

        username,

        password

    ))

    user = cursor.fetchone()

    connection.close()

    return user


# =========================================================
# CHECK USERNAME
# =========================================================

def user_exists(username):

    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute("""
        SELECT id
        FROM users
        WHERE username = ?
    """, (

        username,

    ))

    user = cursor.fetchone()

    connection.close()

    return user is not None


# =========================================================
# CHECK EMAIL
# =========================================================

def email_exists(email):

    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute("""
        SELECT id
        FROM users
        WHERE email = ?
    """, (

        email,

    ))

    user = cursor.fetchone()

    connection.close()

    return user is not None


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

    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute("""
        INSERT INTO transactions (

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

        VALUES (

            ?, ?, ?, ?, ?, ?, ?, ?, ?,

            ?, ?, ?, ?, ?, ?, ?

        )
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

    connection = get_connection()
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
# GET SINGLE TRANSACTION
# =========================================================

def get_transaction(transaction_id):

    connection = get_connection()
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
# SAVE FRAUD ALERT
# =========================================================

def save_fraud_alert(

    transaction_id,

    alert_type,

    message,

    severity

):

    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute("""
        INSERT INTO fraud_alerts (

            transaction_id,

            alert_type,

            message,

            severity,

            created_at

        )

        VALUES (?, ?, ?, ?, ?)
    """, (

        transaction_id,

        alert_type,

        message,

        severity,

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

    connection = get_connection()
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
# DASHBOARD STATISTICS
# =========================================================

def get_dashboard_stats():

    connection = get_connection()
    cursor = connection.cursor()

    # =====================================================
    # TOTAL TRANSACTIONS
    # =====================================================

    cursor.execute("""
        SELECT COUNT(*)
        FROM transactions
    """)

    total = cursor.fetchone()[0]

    # =====================================================
    # FRAUD
    # =====================================================

    cursor.execute("""
        SELECT COUNT(*)
        FROM transactions
        WHERE prediction = 'Fraud'
    """)

    fraud = cursor.fetchone()[0]

    # =====================================================
    # REVIEW
    # =====================================================

    cursor.execute("""
        SELECT COUNT(*)
        FROM transactions
        WHERE prediction = 'Review'
    """)

    review = cursor.fetchone()[0]

    # =====================================================
    # SAFE
    # =====================================================

    cursor.execute("""
        SELECT COUNT(*)
        FROM transactions
        WHERE prediction = 'Safe'
    """)

    safe = cursor.fetchone()[0]

    # =====================================================
    # HIGH RISK
    # =====================================================

    cursor.execute("""
        SELECT COUNT(*)
        FROM transactions
        WHERE risk_level = 'HIGH'
    """)

    high_risk = cursor.fetchone()[0]

    # =====================================================
    # TOTAL AMOUNT
    # =====================================================

    cursor.execute("""
        SELECT COALESCE(
            SUM(amount),
            0
        )
        FROM transactions
    """)

    total_amount = cursor.fetchone()[0]

    # =====================================================
    # AVERAGE RISK
    # =====================================================

    cursor.execute("""
        SELECT COALESCE(
            AVG(risk_score),
            0
        )
        FROM transactions
    """)

    average_risk = cursor.fetchone()[0]

    connection.close()

    return {

        "total": total,

        "fraud": fraud,

        "review": review,

        "safe": safe,

        "high_risk": high_risk,

        "total_amount": total_amount,

        "average_risk": round(
            average_risk,
            1
        )

    }


# =========================================================
# RUN DATABASE INITIALIZATION
# =========================================================

if __name__ == "__main__":

    init_database()

    print()

    print(
        "=============================================="
    )

    print(
        "        FRAUDSHIELD AI DATABASE"
    )

    print(
        "=============================================="
    )

    print()

    print(
        "Database       : fraudshield.db"
    )

    print(
        "Status         : Connected"
    )

    print(
        "Users          : Enabled"
    )

    print(
        "Email          : Enabled"
    )

    print(
        "Transactions   : Enabled"
    )

    print(
        "Fraud Alerts   : Enabled"
    )

    print()

    print(
        "Database initialization completed."
    )

    print()