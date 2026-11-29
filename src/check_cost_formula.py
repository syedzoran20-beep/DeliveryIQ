
import os
import csv
import math

from sklearn.model_selection import train_test_split
from sklearn.linear_model import LinearRegression
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score
import joblib

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

DATA_PATH = os.path.join(
    BASE_DIR, "data", "Swiggy_Zomato_Orders_Master.csv"
)

MODEL_PATH = os.path.join(
    BASE_DIR, "models", "delivery_cost_model.joblib"
)


def load_data():
    X = []
    y = []

    with open(DATA_PATH, "r", encoding="utf-8-sig", newline="") as file:
        reader = csv.DictReader(file)

        for row in reader:
            try:
                route = float(row["Route_Distance_KM"])
                cost = float(row["Total_Operating_Cost_INR"])

                if route >= 0 and cost >= 0:
                    X.append([route])
                    y.append(cost)

            except (ValueError, TypeError, KeyError):
                continue

    return X, y


def evaluate(name, actual, predicted):
    mae = mean_absolute_error(actual, predicted)
    rmse = math.sqrt(mean_squared_error(actual, predicted))
    r2 = r2_score(actual, predicted)

    print(f"\n{name}")
    print("-" * 40)
    print(f"MAE:  Rs. {mae:.3f}")
    print(f"RMSE: Rs. {rmse:.3f}")
    print(f"R2:   {r2:.4f}")


def main():
    print("\n========== ROUTE-ONLY COST MODEL TEST ==========")

    X, y = load_data()

    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.20, random_state=42
    )

    # Train a simple model using route distance only.
    route_model = LinearRegression()
    route_model.fit(X_train, y_train)

    route_predictions = route_model.predict(X_test)

    evaluate(
        "ROUTE DISTANCE ONLY - LINEAR REGRESSION",
        y_test,
        route_predictions
    )

    print("\n========== LEARNED COST RELATIONSHIP ==========")
    print(f"Cost per route KM: Rs. {route_model.coef_[0]:.4f}")
    print(f"Fixed cost estimate: Rs. {route_model.intercept_:.4f}")

    # Evaluate the existing Random Forest model on the same test records.
    saved_data = joblib.load(MODEL_PATH)
    existing_model = saved_data["model"]

    # Rebuild the full feature dictionaries expected by the saved model.
    full_features = []

    with open(DATA_PATH, "r", encoding="utf-8-sig", newline="") as file:
        reader = csv.DictReader(file)

        for row in reader:
            try:
                full_features.append({
                    "Distance_KM": float(row["Distance_KM"]),
                    "Food_Preparation_Time_Min": float(row["Food_Preparation_Time_Min"]),
                    "Rider_To_Restaurant_Distance_KM": float(row["Rider_To_Restaurant_Distance_KM"]),
                    "Estimated_Travel_Time_Min": float(row["Estimated_Travel_Time_Min"]),
                    "Route_Distance_KM": float(row["Route_Distance_KM"]),
                    "Batch_Size": float(row["Batch_Size"]),
                    "Traffic_Level": row["Traffic_Level"].strip(),
                    "Weather": row["Weather"].strip(),
                    "Rider_Availability_At_Assignment": row["Rider_Availability_At_Assignment"].strip()
                })
            except (ValueError, TypeError, KeyError):
                continue

    _, full_test, _, _ = train_test_split(
        full_features,
        y,
        test_size=0.20,
        random_state=42
    )

    existing_predictions = existing_model.predict(full_test)

    evaluate(
        "EXISTING RANDOM FOREST - ALL FEATURES",
        y_test,
        existing_predictions
    )

    print("\n========== TEST COMPLETE ==========")


if __name__ == "__main__":
    main()
