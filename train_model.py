import os

import joblib
import pandas as pd

from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import train_test_split
from sklearn.metrics import accuracy_score

from config import DATASET_PATH, MODEL_DIR, MODEL_PATH


FEATURES = [
    "amount",
    "transaction_hour",
    "is_new_device",
    "previous_transactions",
    "account_age_days",
    "transaction_frequency",
    "is_international"
]


def train_model():
    data = pd.read_csv(DATASET_PATH)

    X = data[FEATURES]
    y = data["is_fraud"]

    X_train, X_test, y_train, y_test = train_test_split(
        X,
        y,
        test_size=0.25,
        random_state=42,
        stratify=y
    )

    model = RandomForestClassifier(
        n_estimators=200,
        random_state=42,
        class_weight="balanced"
    )

    model.fit(X_train, y_train)

    predictions = model.predict(X_test)

    accuracy = accuracy_score(y_test, predictions)

    os.makedirs(MODEL_DIR, exist_ok=True)

    joblib.dump(
        {
            "model": model,
            "features": FEATURES
        },
        MODEL_PATH
    )

    print("=" * 50)
    print("FraudShield AI Model Training")
    print("=" * 50)
    print(f"Model accuracy: {accuracy * 100:.2f}%")
    print(f"Model saved to: {MODEL_PATH}")
    print("=" * 50)


if __name__ == "__main__":
    train_model()