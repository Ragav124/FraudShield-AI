import os

import joblib
import pandas as pd

from config import MODEL_PATH


# =========================================================
# FRAUDSHIELD AI
# MACHINE LEARNING MODEL
# =========================================================


FEATURES = [
    "amount",
    "transaction_hour",
    "is_new_device",
    "previous_transactions",
    "account_age_days",
    "transaction_frequency",
    "is_international"
]


# =========================================================
# LOAD TRAINED MODEL
# =========================================================

def load_model():
    """
    Load the trained FraudShield machine-learning model.
    """

    if not os.path.exists(MODEL_PATH):

        raise FileNotFoundError(
            "fraud_model.pkl was not found. "
            "Please run train_model.py first."
        )

    model_data = joblib.load(MODEL_PATH)

    return model_data["model"]


# =========================================================
# PREPARE TRANSACTION DATA
# =========================================================

def prepare_transaction(transaction):
    """
    Convert a transaction dictionary into the format
    expected by the trained ML model.
    """

    data = {

        "amount": float(
            transaction["amount"]
        ),

        "transaction_hour": int(
            transaction["transaction_hour"]
        ),

        "is_new_device": int(
            transaction["is_new_device"]
        ),

        "previous_transactions": int(
            transaction["previous_transactions"]
        ),

        "account_age_days": int(
            transaction["account_age_days"]
        ),

        "transaction_frequency": float(
            transaction["transaction_frequency"]
        ),

        "is_international": int(
            transaction["is_international"]
        )

    }

    return pd.DataFrame(
        [data],
        columns=FEATURES
    )


# =========================================================
# GET FRAUD PROBABILITY
# =========================================================

def get_fraud_probability(transaction):
    """
    Return the ML model's estimated fraud probability.
    """

    model = load_model()

    prepared_data = prepare_transaction(
        transaction
    )

    probabilities = model.predict_proba(
        prepared_data
    )[0]

    fraud_probability = probabilities[1]

    return float(
        fraud_probability
    )


# =========================================================
# GET ML RISK SCORE
# =========================================================

def get_ml_risk_score(transaction):
    """
    Convert the ML fraud probability into a
    0-100 risk score.
    """

    probability = get_fraud_probability(
        transaction
    )

    risk_score = round(
        probability * 100
    )

    return max(
        0,
        min(
            risk_score,
            100
        )
    )


# =========================================================
# GET RISK LEVEL
# =========================================================

def get_risk_level(risk_score):

    if risk_score >= 70:

        return "HIGH"

    if risk_score >= 40:

        return "MEDIUM"

    return "LOW"


# =========================================================
# GET PREDICTION
# =========================================================

def get_prediction(risk_score):

    if risk_score >= 70:

        return "Fraud"

    if risk_score >= 40:

        return "Review"

    return "Safe"


# =========================================================
# COMPLETE ML ANALYSIS
# =========================================================

def analyze_with_ml(transaction):

    risk_score = get_ml_risk_score(
        transaction
    )

    risk_level = get_risk_level(
        risk_score
    )

    prediction = get_prediction(
        risk_score
    )

    fraud_probability = round(
        risk_score / 100,
        4
    )

    return {

        "risk_score": risk_score,

        "risk_level": risk_level,

        "prediction": prediction,

        "fraud_probability": fraud_probability

    }


# =========================================================
# TEST MODEL
# =========================================================

if __name__ == "__main__":

    test_transaction = {

        "amount": 85000,

        "transaction_hour": 2,

        "is_new_device": 1,

        "previous_transactions": 1,

        "account_age_days": 20,

        "transaction_frequency": 20,

        "is_international": 1

    }


    try:

        result = analyze_with_ml(
            test_transaction
        )

        print()
        print("=" * 55)
        print("       FRAUDSHIELD AI - ML TEST")
        print("=" * 55)
        print()
        print(
            "Risk Score:",
            result["risk_score"]
        )
        print(
            "Risk Level:",
            result["risk_level"]
        )
        print(
            "Prediction:",
            result["prediction"]
        )
        print(
            "Fraud Probability:",
            result["fraud_probability"]
        )
        print()
        print("=" * 55)

    except Exception as error:

        print()
        print("ML model test failed.")
        print()
        print("Error:", error)