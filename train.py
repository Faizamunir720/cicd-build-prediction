"""
train.py - Train the CI/CD build failure prediction model.

Reads  : data/cicd_build_training_dataset.csv
Writes : model.pkl  (a trained RandomForestClassifier + the feature list)

build_status: 1 = build FAILED, 0 = build SUCCEEDED
(builds with status 1 have more changed files, longer durations, more previous
test failures, more dependency changes and more previous build errors).

Run:  python train.py
"""
import joblib
import pandas as pd
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import accuracy_score, classification_report
from sklearn.model_selection import train_test_split

TRAIN_FILE = "data/cicd_build_training_dataset.csv"
MODEL_FILE = "model.pkl"
TARGET = "build_status"
FEATURES = [
    "changed_files",
    "build_duration",
    "previous_test_failures",
    "dependency_changes",
    "previous_build_errors",
]


def main():
    df = pd.read_csv(TRAIN_FILE)
    X = df[FEATURES]          # build_id and the target are NOT used as features
    y = df[TARGET]

    # Hold out 20% of the data to measure accuracy honestly
    X_train, X_val, y_train, y_val = train_test_split(
        X, y, test_size=0.2, random_state=42, stratify=y
    )
    model = RandomForestClassifier(n_estimators=100, random_state=42)
    model.fit(X_train, y_train)

    y_pred = model.predict(X_val)
    print(f"Validation accuracy: {accuracy_score(y_val, y_pred):.3f}")
    print(classification_report(y_val, y_pred, target_names=["Success (0)", "Failure (1)"]))

    # Retrain on ALL training data for the final model
    model.fit(X, y)
    joblib.dump({"model": model, "features": FEATURES}, MODEL_FILE)
    print(f"Saved trained model to {MODEL_FILE}")


if __name__ == "__main__":
    main()
