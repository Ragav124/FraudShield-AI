from flask import (
    Flask,
    jsonify,
    render_template,
    request,
    redirect,
    url_for,
    session
)

from database import (
    init_database,
    create_user,
    verify_user,
    user_exists,
    email_exists,
    save_transaction,
    save_fraud_alert,
    get_all_transactions,
    get_dashboard_stats,
    get_transaction,
    get_fraud_alerts
)

from model import analyze_with_ml

from datetime import datetime
import random


# =========================================================
# FRAUDSHIELD AI
# MAIN APPLICATION
# =========================================================

app = Flask(__name__)

app.secret_key = "fraudshield-ai-secret-key-2026"


# =========================================================
# DATABASE INITIALIZATION
# =========================================================

init_database()


# =========================================================
# HOME
# =========================================================

@app.route("/")
def home():

    if session.get("logged_in"):
        return redirect(url_for("dashboard"))

    return redirect(url_for("login"))


# =========================================================
# SIGN UP
# =========================================================

@app.route("/signup", methods=["GET", "POST"])
def signup():

    if session.get("logged_in"):
        return redirect(url_for("dashboard"))

    if request.method == "POST":

        username = request.form.get(
            "username",
            ""
        ).strip()

        email = request.form.get(
            "email",
            ""
        ).strip()

        password = request.form.get(
            "password",
            ""
        ).strip()

        confirm_password = request.form.get(
            "confirm_password",
            ""
        ).strip()

        # -------------------------------------------------
        # VALIDATION
        # -------------------------------------------------

        if not username or not email or not password:

            return render_template(
                "signup.html",
                error="Username, email and password are required."
            )

        if len(username) < 3:

            return render_template(
                "signup.html",
                error="Username must contain at least 3 characters."
            )

        if "@" not in email or "." not in email:

            return render_template(
                "signup.html",
                error="Please enter a valid email address."
            )

        if len(password) < 6:

            return render_template(
                "signup.html",
                error="Password must contain at least 6 characters."
            )

        if password != confirm_password:

            return render_template(
                "signup.html",
                error="Passwords do not match."
            )

        # -------------------------------------------------
        # CHECK EXISTING USERNAME
        # -------------------------------------------------

        if user_exists(username):

            return render_template(
                "signup.html",
                error="Username already exists. Please choose another username."
            )

        # -------------------------------------------------
        # CHECK EXISTING EMAIL
        # -------------------------------------------------

        if email_exists(email):

            return render_template(
                "signup.html",
                error="Email address is already registered."
            )

        # -------------------------------------------------
        # CREATE ACCOUNT
        # -------------------------------------------------

        created = create_user(
            username,
            email,
            password
        )

        if not created:

            return render_template(
                "signup.html",
                error="Unable to create the account. Please try again."
            )

        # -------------------------------------------------
        # ACCOUNT CREATED
        # -------------------------------------------------

        return redirect(
            url_for(
                "login",
                registered="success"
            )
        )

    return render_template(
        "signup.html"
    )


# =========================================================
# LOGIN
# =========================================================

@app.route("/login", methods=["GET", "POST"])
def login():

    if session.get("logged_in"):
        return redirect(url_for("dashboard"))

    if request.method == "POST":

        username = request.form.get(
            "username",
            ""
        ).strip()

        password = request.form.get(
            "password",
            ""
        ).strip()

        # -------------------------------------------------
        # CHECK LOGIN
        # -------------------------------------------------

        user = verify_user(
            username,
            password
        )

        if user:

            session["logged_in"] = True

            session["username"] = user["username"]

            session["email"] = user["email"]

            return redirect(
                url_for("dashboard")
            )

        return render_template(
            "login.html",
            error="Invalid username or password."
        )

    registered = request.args.get(
        "registered"
    )

    return render_template(
        "login.html",
        registered=registered
    )


# =========================================================
# LOGOUT
# =========================================================

@app.route("/logout")
def logout():

    session.clear()

    return redirect(
        url_for("login")
    )


# =========================================================
# DASHBOARD
# =========================================================

@app.route("/dashboard")
def dashboard():

    if not session.get("logged_in"):
        return redirect(url_for("login"))

    statistics = get_dashboard_stats()

    transactions_data = get_all_transactions()

    username = session.get(
        "username",
        "admin"
    )

    return render_template(
        "dashboard.html",
        statistics=statistics,
        transactions=transactions_data,
        username=username
    )


# =========================================================
# ANALYZE PAGE
# =========================================================

@app.route("/analyze")
def analyze_page():

    if not session.get("logged_in"):
        return redirect(url_for("login"))

    return render_template(
        "analyze.html"
    )


# =========================================================
# PREDICT TRANSACTION
# =========================================================

@app.route("/predict", methods=["POST"])
def predict():

    if not session.get("logged_in"):
        return redirect(url_for("login"))

    customer_name = request.form.get(
        "customer_name",
        "Unknown"
    ).strip()

    try:

        amount = float(
            request.form.get(
                "amount",
                0
            )
        )

    except (ValueError, TypeError):

        amount = 0

    transaction_type = request.form.get(
        "transaction_type",
        "UPI"
    )

    location = request.form.get(
        "location",
        "Unknown"
    ).strip()

    transaction_time = request.form.get(
        "time",
        ""
    )

    device = request.form.get(
        "device",
        "Mobile"
    )

    try:

        previous_transactions = int(
            request.form.get(
                "previous_transactions",
                0
            ) or 0
        )

    except (ValueError, TypeError):

        previous_transactions = 0

    try:

        account_age_months = int(
            request.form.get(
                "account_age",
                0
            ) or 0
        )

    except (ValueError, TypeError):

        account_age_months = 0

    try:

        transaction_frequency = float(
            request.form.get(
                "frequency",
                0
            ) or 0
        )

    except (ValueError, TypeError):

        transaction_frequency = 0

    international = request.form.get(
        "international",
        "No"
    )

    # =====================================================
    # VALIDATION
    # =====================================================

    if amount <= 0:

        return render_template(
            "analyze.html",
            error="Transaction amount must be greater than zero."
        )

    if previous_transactions < 0:
        previous_transactions = 0

    if account_age_months < 0:
        account_age_months = 0

    if transaction_frequency < 0:
        transaction_frequency = 0

    # =====================================================
    # TRANSACTION HOUR
    # =====================================================

    transaction_hour = 12

    if transaction_time:

        try:

            transaction_hour = int(
                transaction_time.split(":")[0]
            )

        except (ValueError, IndexError):

            transaction_hour = 12

    # =====================================================
    # DEVICE
    # =====================================================

    if device == "Tablet":

        is_new_device = 1

    else:

        is_new_device = 0

    # =====================================================
    # INTERNATIONAL
    # =====================================================

    if international == "Yes":

        is_international = 1

    else:

        is_international = 0

    # =====================================================
    # ACCOUNT AGE
    # =====================================================

    account_age_days = (
        account_age_months * 30
    )

    # =====================================================
    # ML INPUT
    # =====================================================

    transaction_for_ml = {

        "amount": amount,

        "transaction_hour":
            transaction_hour,

        "is_new_device":
            is_new_device,

        "previous_transactions":
            previous_transactions,

        "account_age_days":
            account_age_days,

        "transaction_frequency":
            transaction_frequency,

        "is_international":
            is_international

    }

    # =====================================================
    # RUN AI MODEL
    # =====================================================

    try:

        ml_result = analyze_with_ml(
            transaction_for_ml
        )

    except Exception as error:

        print(
            "ML prediction error:",
            error
        )

        return render_template(
            "analyze.html",
            error=(
                "Unable to run the AI model. "
                "Please make sure fraud_model.pkl "
                "has been trained."
            )
        )

    # =====================================================
    # ML RESULTS
    # =====================================================

    risk_score = ml_result.get(
        "risk_score",
        0
    )

    risk_level = ml_result.get(
        "risk_level",
        "LOW"
    )

    prediction = ml_result.get(
        "prediction",
        "Safe"
    )

    # =====================================================
    # EXPLAINABLE AI REASONS
    # =====================================================

    reasons = []

    if amount >= 50000:

        reasons.append(
            "High transaction amount"
        )

    if transaction_hour <= 5:

        reasons.append(
            "Transaction occurred during unusual hours"
        )

    if is_new_device == 1:

        reasons.append(
            "Transaction from an unusual device"
        )

    if previous_transactions <= 3:

        reasons.append(
            "Very limited previous transaction history"
        )

    if account_age_days <= 30:

        reasons.append(
            "Recently created account"
        )

    if transaction_frequency >= 15:

        reasons.append(
            "High transaction frequency"
        )

    if is_international == 1:

        reasons.append(
            "International transaction"
        )

    if not reasons:

        reasons.append(
            "Transaction pattern appears normal"
        )

    # =====================================================
    # TRANSACTION ID
    # =====================================================

    transaction_id = (

        "TXN-"

        + datetime.now().strftime(
            "%Y%m%d%H%M%S"
        )

        + "-"

        + str(
            random.randint(
                100,
                999
            )
        )

    )

    # =====================================================
    # SAVE TRANSACTION
    # =====================================================

    try:

        save_transaction(

            transaction_id=transaction_id,

            customer_name=customer_name,

            amount=amount,

            transaction_type=transaction_type,

            location=location,

            transaction_time=transaction_time,

            device=device,

            previous_transactions=
                previous_transactions,

            account_age=
                account_age_months,

            transaction_frequency=
                transaction_frequency,

            international=international,

            risk_score=risk_score,

            risk_level=risk_level,

            prediction=prediction,

            reasons=" | ".join(
                reasons
            )

        )

    except Exception as error:

        print(
            "Database save error:",
            error
        )

        return render_template(
            "analyze.html",
            error=(
                "Unable to save the transaction. "
                "Please restart the application "
                "after updating the database."
            )
        )

    # =====================================================
    # FRAUD ALERT
    # =====================================================

    if prediction == "Fraud":

        save_fraud_alert(

            transaction_id=transaction_id,

            alert_type=
                "AI Fraud Detection",

            message=(

                f"FraudShield AI detected "
                f"a high-risk transaction for "
                f"{customer_name}. "
                f"Risk score: "
                f"{risk_score}/100."

            ),

            severity="High"

        )

    elif prediction == "Review":

        save_fraud_alert(

            transaction_id=transaction_id,

            alert_type=
                "AI Transaction Review",

            message=(

                f"FraudShield AI marked "
                f"the transaction for "
                f"{customer_name} "
                f"for additional review. "
                f"Risk score: "
                f"{risk_score}/100."

            ),

            severity="Medium"

        )

    # =====================================================
    # RESULT
    # =====================================================

    return render_template(

        "result.html",

        transaction_id=transaction_id,

        customer_name=customer_name,

        amount=amount,

        transaction_type=transaction_type,

        location=location,

        risk_score=risk_score,

        risk_level=risk_level,

        prediction=prediction,

        reasons=reasons

    )


# =========================================================
# TRANSACTIONS
# =========================================================

@app.route("/transactions")
def transactions():

    if not session.get("logged_in"):
        return redirect(url_for("login"))

    transactions_data = get_all_transactions()

    return render_template(
        "transactions.html",
        transactions=transactions_data
    )


# =========================================================
# TRANSACTION DETAILS
# =========================================================

@app.route("/transaction/<transaction_id>")
def transaction_details(transaction_id):

    if not session.get("logged_in"):
        return redirect(url_for("login"))

    transaction = get_transaction(
        transaction_id
    )

    if transaction is None:

        return (
            "Transaction not found",
            404
        )

    reasons = []

    if transaction["reasons"]:

        reasons = (
            transaction["reasons"]
            .split("|")
        )

    return render_template(

        "transaction_details.html",

        transaction=transaction,

        reasons=reasons

    )


# =========================================================
# FRAUD ALERTS
# =========================================================

@app.route("/alerts")
def alerts():

    if not session.get("logged_in"):
        return redirect(url_for("login"))

    alerts_data = get_fraud_alerts()

    return render_template(
        "alerts.html",
        alerts=alerts_data
    )


# =========================================================
# ANALYTICS
# =========================================================

@app.route("/analytics")
def analytics():

    if not session.get("logged_in"):
        return redirect(url_for("login"))

    statistics = get_dashboard_stats()

    transactions_data = get_all_transactions()

    return render_template(

        "analytics.html",

        statistics=statistics,

        transactions=transactions_data

    )


# =========================================================
# TRANSACTION MAP
# =========================================================

@app.route("/map")
def transaction_map():

    if not session.get("logged_in"):
        return redirect(url_for("login"))

    transactions_data = get_all_transactions()

    return render_template(

        "map.html",

        transactions=transactions_data

    )


# =========================================================
# TRANSACTION MAP API
# =========================================================

@app.route("/api/map-data")
def map_data():

    if not session.get("logged_in"):

        return jsonify({

            "success": False,

            "message":
                "Please login first."

        }), 401

    transactions_data = get_all_transactions()

    data = []

    for transaction in transactions_data:

        data.append({

            "transaction_id":
                transaction["transaction_id"],

            "customer_name":
                transaction["customer_name"],

            "amount":
                transaction["amount"],

            "location":
                transaction["location"],

            "prediction":
                transaction["prediction"],

            "risk_score":
                transaction["risk_score"],

            "risk_level":
                transaction["risk_level"],

            "transaction_type":
                transaction["transaction_type"],

            "created_at":
                transaction["created_at"]

        })

    return jsonify({

        "success": True,

        "transactions": data

    })


# =========================================================
# AI ASSISTANT PAGE
# =========================================================

@app.route("/assistant")
def assistant():

    if not session.get("logged_in"):
        return redirect(url_for("login"))

    username = session.get(
        "username",
        "admin"
    )

    return render_template(

        "assistant.html",

        username=username

    )


# =========================================================
# AI ASSISTANT API
# =========================================================

@app.route(
    "/api/assistant",
    methods=["POST"]
)
def assistant_api():

    if not session.get("logged_in"):

        return jsonify({

            "success": False,

            "message":
                "Please login first."

        }), 401

    data = request.get_json(
        silent=True
    ) or {}

    message = data.get(
        "message",
        ""
    ).strip().lower()

    if not message:

        return jsonify({

            "success": False,

            "message":
                "Please enter a question."

        })

    transactions_data = get_all_transactions()

    total = len(
        transactions_data
    )

    fraud_transactions = [

        transaction

        for transaction
        in transactions_data

        if transaction["prediction"]
        == "Fraud"

    ]

    review_transactions = [

        transaction

        for transaction
        in transactions_data

        if transaction["prediction"]
        == "Review"

    ]

    safe_transactions = [

        transaction

        for transaction
        in transactions_data

        if transaction["prediction"]
        == "Safe"

    ]

    high_risk_transactions = [

        transaction

        for transaction
        in transactions_data

        if transaction["risk_level"]
        == "HIGH"

    ]

    fraud_count = len(
        fraud_transactions
    )

    review_count = len(
        review_transactions
    )

    safe_count = len(
        safe_transactions
    )

    high_risk_count = len(
        high_risk_transactions
    )

    total_amount = sum(

        float(
            transaction["amount"] or 0
        )

        for transaction
        in transactions_data

    )

    fraud_amount = sum(

        float(
            transaction["amount"] or 0
        )

        for transaction
        in fraud_transactions

    )

    review_amount = sum(

        float(
            transaction["amount"] or 0
        )

        for transaction
        in review_transactions

    )

    if total > 0:

        average_risk = sum(

            float(
                transaction["risk_score"] or 0
            )

            for transaction
            in transactions_data

        ) / total

        average_risk = round(
            average_risk,
            1
        )

    else:

        average_risk = 0

    highest_risk = None

    if transactions_data:

        highest_risk = max(

            transactions_data,

            key=lambda transaction:
                float(
                    transaction["risk_score"] or 0
                )

        )

    latest_transaction = None

    if transactions_data:

        latest_transaction = (
            transactions_data[0]
        )

    customer_match = None

    for transaction in transactions_data:

        customer_name = str(
            transaction["customer_name"]
        ).lower()

        if customer_name in message:

            customer_match = transaction

            break

    # =====================================================
    # RESPONSE
    # =====================================================

    if (
        message in ["hi", "hello", "hey"]
        or message.startswith("hi ")
        or message.startswith("hello ")
        or message.startswith("hey ")
    ):

        response = (

            "Hello! I'm Aegis, your "
            "FraudShield AI security assistant.\n\n"

            "I can help you understand:\n"

            "• Fraud transactions\n"
            "• Safe transactions\n"
            "• Transactions requiring review\n"
            "• High-risk activity\n"
            "• Transaction amounts\n"
            "• Customer transactions\n"
            "• Security summaries\n"
            "• Risk analysis\n\n"

            "Ask me anything about your "
            "FraudShield transaction data."

        )

    elif (
        "security summary" in message
        or "overall summary" in message
        or "give me summary" in message
        or message == "summary"
    ):

        response = (

            "FraudShield AI Security Summary\n\n"

            f"Total transactions: {total}\n"

            f"Fraud transactions: "
            f"{fraud_count}\n"

            f"Transactions for review: "
            f"{review_count}\n"

            f"Safe transactions: "
            f"{safe_count}\n"

            f"High-risk transactions: "
            f"{high_risk_count}\n"

            f"Average risk score: "
            f"{average_risk}%\n"

            f"Total transaction value: "
            f"₹{total_amount:,.2f}\n\n"

            "The AI continuously evaluates "
            "transaction behavior and risk indicators."

        )

    elif (
        "fraud" in message
        and (
            "how many" in message
            or "count" in message
            or "number" in message
            or "total" in message
        )
    ):

        response = (

            f"There are {fraud_count} "
            f"fraud transaction(s) "
            f"in the database.\n\n"

            f"Total value involved: "
            f"₹{fraud_amount:,.2f}."

        )

    elif (
        "fraud amount" in message
        or "amount of fraud" in message
        or "fraud value" in message
    ):

        response = (

            f"The total value of transactions "
            f"classified as fraud is "
            f"₹{fraud_amount:,.2f}."

        )

    elif (
        "high risk" in message
        or "high-risk" in message
        or "highest risk" in message
    ):

        if highest_risk:

            response = (

                f"There are {high_risk_count} "
                f"high-risk transaction(s).\n\n"

                f"Highest recorded risk:\n"

                f"Customer: "
                f"{highest_risk['customer_name']}\n"

                f"Amount: "
                f"₹{float(highest_risk['amount']):,.2f}\n"

                f"Risk score: "
                f"{highest_risk['risk_score']}%\n"

                f"Status: "
                f"{highest_risk['prediction']}"

            )

        else:

            response = (
                "There are currently no "
                "high-risk transactions."
            )

    elif (
        "safe" in message
        and (
            "how many" in message
            or "count" in message
            or "number" in message
            or "total" in message
        )
    ):

        response = (

            f"There are {safe_count} "
            f"safe transaction(s) "
            f"in the database."

        )

    elif (
        "review" in message
        and (
            "how many" in message
            or "count" in message
            or "number" in message
            or "total" in message
        )
    ):

        response = (

            f"There are {review_count} "
            f"transaction(s) currently "
            f"marked for review.\n\n"

            f"Review transaction value: "
            f"₹{review_amount:,.2f}."

        )

    elif (
        "total transaction" in message
        or "all transaction" in message
        or "how many transaction" in message
    ):

        response = (

            f"FraudShield AI has processed "
            f"{total} transaction(s).\n\n"

            f"Total transaction value: "
            f"₹{total_amount:,.2f}."

        )

    elif (
        "total amount" in message
        or "total value" in message
        or "transaction value" in message
    ):

        response = (

            f"The total value of all analyzed "
            f"transactions is "
            f"₹{total_amount:,.2f}."

        )

    elif (
        "average risk" in message
        or "average score" in message
        or "risk average" in message
    ):

        response = (

            f"The current average transaction "
            f"risk score is {average_risk}%."

        )

    elif (
        "latest transaction" in message
        or "recent transaction" in message
        or "last transaction" in message
    ):

        if latest_transaction:

            response = (

                "Latest transaction:\n\n"

                f"Customer: "
                f"{latest_transaction['customer_name']}\n"

                f"Amount: "
                f"₹{float(latest_transaction['amount']):,.2f}\n"

                f"Location: "
                f"{latest_transaction['location']}\n"

                f"Risk: "
                f"{latest_transaction['risk_score']}%\n"

                f"Status: "
                f"{latest_transaction['prediction']}"

            )

        else:

            response = (
                "There are no transactions "
                "in the database yet."
            )

    elif customer_match:

        response = (

            f"I found a transaction for "
            f"{customer_match['customer_name']}.\n\n"

            f"Transaction ID: "
            f"{customer_match['transaction_id']}\n"

            f"Amount: "
            f"₹{float(customer_match['amount']):,.2f}\n"

            f"Type: "
            f"{customer_match['transaction_type']}\n"

            f"Location: "
            f"{customer_match['location']}\n"

            f"Risk score: "
            f"{customer_match['risk_score']}%\n"

            f"Risk level: "
            f"{customer_match['risk_level']}\n"

            f"Status: "
            f"{customer_match['prediction']}"

        )

    elif (
        "what can you do" in message
        or "help" in message
        or "features" in message
    ):

        response = (

            "I'm Aegis, the FraudShield AI assistant.\n\n"

            "I can answer questions about:\n\n"

            "• Total transactions\n"
            "• Fraud count and value\n"
            "• Safe transactions\n"
            "• Review transactions\n"
            "• High-risk activity\n"
            "• Average risk score\n"
            "• Total transaction value\n"
            "• Latest transaction\n"
            "• Customer transaction details\n"
            "• Overall security status"

        )

    else:

        response = (

            "I can help you analyze your "
            "FraudShield transaction data.\n\n"

            "Try asking:\n\n"

            "• How many fraud transactions are there?\n"
            "• How many safe transactions?\n"
            "• How many transactions need review?\n"
            "• Show me the highest risk transaction.\n"
            "• What is the average risk score?\n"
            "• What is the total transaction value?\n"
            "• What is the latest transaction?\n"
            "• Give me a security summary."

        )

    return jsonify({

        "success": True,

        "response": response,

        "assistant": "Aegis",

        "stats": {

            "total": total,

            "fraud": fraud_count,

            "review": review_count,

            "safe": safe_count,

            "high_risk": high_risk_count,

            "average_risk": average_risk,

            "total_amount": total_amount

        }

    })


# =========================================================
# PROFILE
# =========================================================

@app.route("/profile")
def profile():

    if not session.get("logged_in"):
        return redirect(url_for("login"))

    username = session.get(
        "username",
        "admin"
    )

    email = session.get(
        "email",
        ""
    )

    return render_template(

        "profile.html",

        username=username,

        email=email

    )


# =========================================================
# HEALTH CHECK
# =========================================================

@app.route("/health")
def health():

    return jsonify({

        "status":
            "online",

        "application":
            "FraudShield AI",

        "database":
            "connected",

        "ml_model":
            "connected",

        "ai_assistant":
            "Aegis AI"

    })


# =========================================================
# START APPLICATION
# =========================================================

if __name__ == "__main__":

    print()

    print(
        "=================================================="
    )

    print(
        "                 FRAUDSHIELD AI"
    )

    print(
        "=================================================="
    )

    print()

    print(
        "Application    : ONLINE"
    )

    print(
        "Database       : CONNECTED"
    )

    print(
        "Authentication : SIGNUP + LOGIN"
    )

    print(
        "AI Assistant   : AEGIS READY"
    )

    print(
        "Transaction Map: READY"
    )

    print()

    print(
        "URL:"
    )

    print(
        "http://127.0.0.1:5000"
    )

    print()

    print(
        "=================================================="
    )

    print()

    app.run(
        debug=True
    )