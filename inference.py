"""
inference.py - Predict whether CI/CD builds will succeed or fail.

Inside the container:
  input  : /input/data/cicd_build_test_data.csv   (mounted from ./test/input)
  model  : /app/model.pkl                         (baked into the image)
  output : /output/predictions.csv                (mounted to ./test/output)

The target column build_status is removed before prediction, so the model
only sees the input features.
"""
import os

import joblib
import pandas as pd

INPUT_FILE = os.getenv("INPUT_FILE", "/input/data/cicd_build_test_data.csv")
OUTPUT_FILE = os.getenv("OUTPUT_FILE", "/output/predictions.csv")
MODEL_FILE = os.getenv("MODEL_FILE", "/app/model.pkl")
TARGET = "build_status"
LABELS = {0: "SUCCESS", 1: "FAILURE"}


def main():
    print(f"Loading model from {MODEL_FILE}")
    bundle = joblib.load(MODEL_FILE)
    model, features = bundle["model"], bundle["features"]

    print(f"Reading test data from {INPUT_FILE}")
    df = pd.read_csv(INPUT_FILE)

    # Exclude the target variable from the input features
    X = df.drop(columns=[TARGET], errors="ignore")[features]

    predictions = model.predict(X)
    failure_probability = model.predict_proba(X)[:, list(model.classes_).index(1)]

    results = pd.DataFrame({
        "build_id": df["build_id"] if "build_id" in df.columns else range(1, len(df) + 1),
        "predicted_build_status": predictions,
        "prediction": [LABELS[int(p)] for p in predictions],
        "failure_probability": failure_probability.round(3),
    })

    os.makedirs(os.path.dirname(OUTPUT_FILE), exist_ok=True)
    results.to_csv(OUTPUT_FILE, index=False)

    print(f"Predicted {len(results)} builds: "
          f"{(predictions == 0).sum()} SUCCESS, {(predictions == 1).sum()} FAILURE")
    print(f"Predictions saved to {OUTPUT_FILE}")
    print(results.head(10).to_string(index=False))

    # If true labels were supplied, report accuracy (for information only)
    if TARGET in df.columns:
        accuracy = (df[TARGET].values == predictions).mean()
        print(f"Accuracy against provided build_status: {accuracy:.3f}")


if __name__ == "__main__":
    main()
