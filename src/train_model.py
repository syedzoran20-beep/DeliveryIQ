
import csv
import json
import sys
from pathlib import Path
from datetime import datetime

import numpy as np
import joblib

from sklearn.feature_extraction import DictVectorizer
from sklearn.pipeline import Pipeline
from sklearn.linear_model import LinearRegression
from sklearn.ensemble import RandomForestRegressor
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score

ROOT = Path(__file__).resolve().parent.parent
DATA_FILE = ROOT / "data" / "Swiggy_Zomato_Orders_Master.csv"
MODEL_DIR = ROOT / "models"
REPORT_DIR = ROOT / "reports"

MODEL_DIR.mkdir(exist_ok=True)
REPORT_DIR.mkdir(exist_ok=True)


def load_dataset():
    X, y = [], []

    with open(DATA_FILE, "r", encoding="utf-8-sig", newline="") as f:
        for row in csv.DictReader(f):
            dt = datetime.strptime(
                row["Order_Date"] + " " + row["Order_Time"],
                "%Y-%m-%d %H:%M"
            )

            features = {
                "Distance_KM": float(row["Distance_KM"]),
                "Food_Preparation_Time_Min": float(row["Food_Preparation_Time_Min"]),
                "Restaurant_Latitude": float(row["Restaurant_Latitude"]),
                "Restaurant_Longitude": float(row["Restaurant_Longitude"]),
                "Customer_Latitude": float(row["Customer_Latitude"]),
                "Customer_Longitude": float(row["Customer_Longitude"]),
                "Rider_To_Restaurant_Distance_KM": float(
                    row["Rider_To_Restaurant_Distance_KM"]
                ),
                "Order_Hour": dt.hour,
                "Order_Minute": dt.minute,
                "Order_Weekday": dt.weekday(),
                "Restaurant_Area": row["Restaurant_Area"],
                "Customer_Area": row["Customer_Area"],
                "Traffic_Level": row["Traffic_Level"],
                "Weather": row["Weather"],
                "Rider_Availability": row["Rider_Availability_At_Assignment"],
            }

            target = float(row["Actual_Delivery_Time_Min"])

            if target > 0:
                X.append(features)
                y.append(target)

    if len(X) < 100:
        raise ValueError("Insufficient valid training records.")

    return X, np.asarray(y, dtype=float)


def make_model(regressor):
    return Pipeline([
        ("vectorizer", DictVectorizer(sparse=True)),
        ("regressor", regressor)
    ])


def metrics(model, X, y):
    pred = model.predict(X)

    return {
        "MAE": round(float(mean_absolute_error(y, pred)), 3),
        "RMSE": round(float(np.sqrt(mean_squared_error(y, pred))), 3),
        "R2": round(float(r2_score(y, pred)), 4)
    }


def main():
    print("\n========== DELIVERY TIME MODEL TRAINING ==========")

    X, y = load_dataset()
    print("Valid records:", len(X))

    rng = np.random.default_rng(42)
    indices = rng.permutation(len(X))

    n = len(indices)
    a = int(n * 0.60)
    b = int(n * 0.75)
    c = int(n * 0.85)

    train_idx = indices[:a]
    validation_idx = indices[a:b]
    calibration_idx = indices[b:c]
    test_idx = indices[c:]

    def take(data, idx):
        return [data[i] for i in idx]

    X_train = take(X, train_idx)
    X_val = take(X, validation_idx)
    X_cal = take(X, calibration_idx)
    X_test = take(X, test_idx)

    y_train = y[train_idx]
    y_val = y[validation_idx]
    y_cal = y[calibration_idx]
    y_test = y[test_idx]

    print("Training:", len(X_train))
    print("Validation:", len(X_val))
    print("Calibration:", len(X_cal))
    print("Testing:", len(X_test))

    models = {
        "Linear Regression": make_model(LinearRegression()),
        "Random Forest": make_model(
            RandomForestRegressor(
                n_estimators=300,
                max_depth=12,
                min_samples_split=4,
                min_samples_leaf=2,
                random_state=42,
                n_jobs=-1
            )
        )
    }

    validation_results = {}

    for name, model in models.items():
        print("\nTraining:", name)
        model.fit(X_train, y_train)

        result = metrics(model, X_val, y_val)
        validation_results[name] = result

        print("Validation MAE:", result["MAE"])
        print("Validation RMSE:", result["RMSE"])
        print("Validation R2:", result["R2"])

    best_name = min(
        validation_results,
        key=lambda name: validation_results[name]["MAE"]
    )
    best_model = models[best_name]

    # Calibrate a nominal 90% conformal prediction interval.
    cal_predictions = best_model.predict(X_cal)
    residuals = np.abs(y_cal - cal_predictions)

    rank = min(
        len(residuals),
        int(np.ceil((len(residuals) + 1) * 0.90))
    )
    interval_radius = float(np.sort(residuals)[rank - 1])

    # Evaluate only once on the held-out test set.
    test_metrics = metrics(best_model, X_test, y_test)
    test_predictions = best_model.predict(X_test)

    coverage = float(np.mean(
        (y_test >= test_predictions - interval_radius) &
        (y_test <= test_predictions + interval_radius)
    ))

    print("\n========== FINAL TEST RESULTS ==========")
    print("Selected model:", best_name)
    print("MAE:", test_metrics["MAE"], "minutes")
    print("RMSE:", test_metrics["RMSE"], "minutes")
    print("R2:", test_metrics["R2"])
    print("90% interval radius:", round(interval_radius, 2), "minutes")
    print("Observed test coverage:", round(coverage * 100, 2), "%")

    bundle = {
        "model": best_model,
        "model_name": best_name,
        "interval_radius_90": interval_radius,
        "feature_version": 1
    }

    model_path = MODEL_DIR / "delivery_time_model.joblib"
    joblib.dump(bundle, model_path)

    report = {
        "records": len(X),
        "split": {
            "training": len(X_train),
            "validation": len(X_val),
            "calibration": len(X_cal),
            "testing": len(X_test)
        },
        "validation_results": validation_results,
        "selected_model": best_name,
        "test_results": test_metrics,
        "prediction_interval": {
            "nominal_level": 0.90,
            "radius_minutes": round(interval_radius, 3),
            "observed_test_coverage": round(coverage, 4)
        }
    }

    with open(REPORT_DIR / "model_results.json", "w") as f:
        json.dump(report, f, indent=4)

    print("\nModel saved:", model_path)
    print("Report saved:", REPORT_DIR / "model_results.json")
    print("\nTRAINING COMPLETED SUCCESSFULLY")


if __name__ == "__main__":
    try:
        main()
    except Exception as error:
        print("\nTRAINING FAILED:", repr(error))
        raise
