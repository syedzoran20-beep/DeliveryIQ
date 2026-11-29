
import os
import csv
import json
import math
import joblib

from sklearn.ensemble import RandomForestRegressor
from sklearn.feature_extraction import DictVectorizer
from sklearn.pipeline import Pipeline
from sklearn.model_selection import train_test_split
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score


# --------------------------------------------------
# PROJECT PATHS
# --------------------------------------------------

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

DATA_PATH = os.path.join(
    BASE_DIR, "data", "Swiggy_Zomato_Orders_Master.csv"
)

MODEL_DIR = os.path.join(BASE_DIR, "models")
REPORT_DIR = os.path.join(BASE_DIR, "reports")

MODEL_PATH = os.path.join(
    MODEL_DIR, "delivery_cost_model.joblib"
)

REPORT_PATH = os.path.join(
    REPORT_DIR, "cost_model_results.json"
)

os.makedirs(MODEL_DIR, exist_ok=True)
os.makedirs(REPORT_DIR, exist_ok=True)


# --------------------------------------------------
# FEATURES USED FOR COST PREDICTION
# --------------------------------------------------

NUMERIC_FEATURES = [
    "Distance_KM",
    "Food_Preparation_Time_Min",
    "Rider_To_Restaurant_Distance_KM",
    "Estimated_Travel_Time_Min",
    "Route_Distance_KM",
    "Batch_Size",
]

CATEGORICAL_FEATURES = [
    "Traffic_Level",
    "Weather",
    "Rider_Availability_At_Assignment",
]


def number(value):
    return float(value)


def load_dataset():
    features = []
    targets = []

    with open(DATA_PATH, "r", encoding="utf-8-sig", newline="") as file:
        reader = csv.DictReader(file)

        for row in reader:
            try:
                feature_row = {}

                for column in NUMERIC_FEATURES:
                    feature_row[column] = number(row[column])

                for column in CATEGORICAL_FEATURES:
                    feature_row[column] = row[column].strip()

                target = number(row["Total_Operating_Cost_INR"])

                if target < 0:
                    continue

                features.append(feature_row)
                targets.append(target)

            except (ValueError, TypeError, KeyError):
                continue

    return features, targets


# --------------------------------------------------
# TRAIN MODEL
# --------------------------------------------------

def train_cost_model():

    print("\n========== DELIVERY COST MODEL TRAINING ==========\n")

    if not os.path.exists(DATA_PATH):
        raise FileNotFoundError(
            f"Dataset not found: {DATA_PATH}"
        )

    X, y = load_dataset()

    if len(X) < 20:
        raise ValueError(
            "Not enough valid records to train the cost model."
        )

    print(f"Valid dataset records: {len(X)}")

    X_train, X_test, y_train, y_test = train_test_split(
        X,
        y,
        test_size=0.20,
        random_state=42
    )

    model = Pipeline([
        ("vectorizer", DictVectorizer()),
        ("regressor", RandomForestRegressor(
            n_estimators=300,
            max_depth=None,
            min_samples_leaf=2,
            random_state=42,
            n_jobs=-1
        ))
    ])

    print("Training Random Forest cost model...")

    model.fit(X_train, y_train)

    predictions = model.predict(X_test)

    mae = mean_absolute_error(y_test, predictions)
    rmse = math.sqrt(mean_squared_error(y_test, predictions))
    r2 = r2_score(y_test, predictions)

    # --------------------------------------------------
    # SAVE MODEL
    # --------------------------------------------------

    saved_data = {
        "model": model,
        "target": "Total_Operating_Cost_INR",
        "numeric_features": NUMERIC_FEATURES,
        "categorical_features": CATEGORICAL_FEATURES,
        "training_records": len(X_train),
        "testing_records": len(X_test)
    }

    joblib.dump(saved_data, MODEL_PATH)

    # --------------------------------------------------
    # SAVE EVALUATION REPORT
    # --------------------------------------------------

    report = {
        "model_name": "Random Forest Regressor",
        "target": "Total_Operating_Cost_INR",
        "records": len(X),
        "split": {
            "training": len(X_train),
            "testing": len(X_test)
        },
        "test_results": {
            "MAE_INR": round(float(mae), 3),
            "RMSE_INR": round(float(rmse), 3),
            "R2": round(float(r2), 4)
        }
    }

    with open(REPORT_PATH, "w", encoding="utf-8") as file:
        json.dump(report, file, indent=4)

    # --------------------------------------------------
    # DISPLAY RESULTS
    # --------------------------------------------------

    print("\n========== COST MODEL RESULTS ==========")
    print(f"Training records : {len(X_train)}")
    print(f"Testing records  : {len(X_test)}")
    print(f"MAE              : ₹{mae:.2f}")
    print(f"RMSE             : ₹{rmse:.2f}")
    print(f"R2 Score         : {r2:.4f}")

    print("\nModel saved to:")
    print(MODEL_PATH)

    print("\nEvaluation report saved to:")
    print(REPORT_PATH)

    print("\nCost model training completed!")
    print("========================================\n")


if __name__ == "__main__":
    train_cost_model()
