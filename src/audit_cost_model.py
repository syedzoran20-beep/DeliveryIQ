
import os
import csv
import json
import math
import joblib

from sklearn.model_selection import train_test_split
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score

# --------------------------------------------------
# PROJECT PATHS
# --------------------------------------------------

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

DATA_PATH = os.path.join(
    BASE_DIR, "data", "Swiggy_Zomato_Orders_Master.csv"
)

MODEL_PATH = os.path.join(
    BASE_DIR, "models", "delivery_cost_model.joblib"
)

REPORT_PATH = os.path.join(
    BASE_DIR, "reports", "cost_model_results.json"
)


# --------------------------------------------------
# LOAD DATASET
# --------------------------------------------------

def load_dataset():

    features = []
    targets = []

    numeric = [
        "Distance_KM",
        "Food_Preparation_Time_Min",
        "Rider_To_Restaurant_Distance_KM",
        "Estimated_Travel_Time_Min",
        "Route_Distance_KM",
        "Batch_Size"
    ]

    categorical = [
        "Traffic_Level",
        "Weather",
        "Rider_Availability_At_Assignment"
    ]

    with open(DATA_PATH, "r", encoding="utf-8-sig", newline="") as file:

        reader = csv.DictReader(file)

        for row in reader:

            try:
                item = {}

                for column in numeric:
                    item[column] = float(row[column])

                for column in categorical:
                    item[column] = row[column].strip()

                target = float(row["Total_Operating_Cost_INR"])

                if target >= 0:
                    features.append(item)
                    targets.append(target)

            except (ValueError, TypeError, KeyError):
                continue

    return features, targets


# --------------------------------------------------
# AUDIT
# --------------------------------------------------

def main():

    print("\n========== COST MODEL GENERALIZATION AUDIT ==========\n")

    if not os.path.exists(MODEL_PATH):
        raise FileNotFoundError("Trained cost model not found.")

    X, y = load_dataset()

    saved_data = joblib.load(MODEL_PATH)
    model = saved_data["model"]

    print("Dataset records:", len(X))

    # Reproduce the original 80/20 split.
    X_train, X_test, y_train, y_test = train_test_split(
        X,
        y,
        test_size=0.20,
        random_state=42
    )

    # --------------------------------------------------
    # MODEL PERFORMANCE
    # --------------------------------------------------

    predictions = model.predict(X_test)

    mae = mean_absolute_error(y_test, predictions)
    rmse = math.sqrt(mean_squared_error(y_test, predictions))
    r2 = r2_score(y_test, predictions)

    # Simple baseline: predict training-set mean for every order.
    baseline = sum(y_train) / len(y_train)

    baseline_predictions = [baseline] * len(y_test)

    baseline_mae = mean_absolute_error(
        y_test, baseline_predictions
    )

    baseline_rmse = math.sqrt(
        mean_squared_error(y_test, baseline_predictions)
    )

    print("\n========== TEST PERFORMANCE ==========")

    print(f"Model MAE:       Rs. {mae:.3f}")
    print(f"Model RMSE:      Rs. {rmse:.3f}")
    print(f"Model R2:        {r2:.4f}")

    print("\n========== BASELINE COMPARISON ==========")

    print(f"Baseline MAE:    Rs. {baseline_mae:.3f}")
    print(f"Baseline RMSE:   Rs. {baseline_rmse:.3f}")

    # --------------------------------------------------
    # FEATURE IMPORTANCE
    # --------------------------------------------------

    vectorizer = model.named_steps["vectorizer"]
    regressor = model.named_steps["regressor"]

    feature_names = vectorizer.get_feature_names_out()
    importances = regressor.feature_importances_

    ranked = sorted(
        zip(feature_names, importances),
        key=lambda item: item[1],
        reverse=True
    )

    print("\n========== TOP 15 FEATURE IMPORTANCES ==========")

    for name, importance in ranked[:15]:
        print(f"{name}: {importance:.5f}")

    # --------------------------------------------------
    # REPORT COMPARISON
    # --------------------------------------------------

    if os.path.exists(REPORT_PATH):

        with open(REPORT_PATH, "r", encoding="utf-8") as file:
            report = json.load(file)

        reported = report.get("test_results", {})

        print("\n========== SAVED REPORT COMPARISON ==========")

        print("Reported MAE:", reported.get("MAE_INR"))
        print("Recalculated MAE:", round(mae, 3))

        print("Reported R2:", reported.get("R2"))
        print("Recalculated R2:", round(r2, 4))

    print("\n========== AUDIT COMPLETE ==========")

    print(
        "\nNote: Feature importance indicates predictive usefulness, "
        "not causation or proof of data leakage."
    )


if __name__ == "__main__":
    main()
