
import os
import json
import joblib
from datetime import datetime

# --------------------------------------------------
# PROJECT PATHS
# --------------------------------------------------

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

MODEL_PATH = os.path.join(
    BASE_DIR, "models", "delivery_time_model.joblib"
)

REPORT_PATH = os.path.join(
    BASE_DIR, "reports", "model_results.json"
)

# --------------------------------------------------
# LOAD TRAINED MODEL
# --------------------------------------------------

def load_model():

    if not os.path.exists(MODEL_PATH):
        raise FileNotFoundError(
            "Trained model not found. Run: python src/train_model.py"
        )

    saved_data = joblib.load(MODEL_PATH)

    return saved_data["model"]


# --------------------------------------------------
# LOAD CALIBRATED INTERVAL RADIUS
# --------------------------------------------------

def load_interval_radius():

    if not os.path.exists(MODEL_PATH):
        return 12.09

    saved_data = joblib.load(MODEL_PATH)

    return float(saved_data["interval_radius_90"])
# --------------------------------------------------
# PREPARE ORDER INPUT
# --------------------------------------------------

def prepare_order(
    order_date,
    order_time,
    restaurant_area,
    customer_area,
    distance_km,
    preparation_time,
    traffic,
    weather,
    restaurant_latitude,
    restaurant_longitude,
    customer_latitude,
    customer_longitude,
    rider_distance,
    rider_availability
):

    order_datetime = datetime.strptime(
        f"{order_date} {order_time}",
        "%Y-%m-%d %H:%M"
    )

    features = {
        "Distance_KM": float(distance_km),

        "Food_Preparation_Time_Min": float(preparation_time),

        "Restaurant_Latitude": float(restaurant_latitude),
        "Restaurant_Longitude": float(restaurant_longitude),

        "Customer_Latitude": float(customer_latitude),
        "Customer_Longitude": float(customer_longitude),

        "Rider_To_Restaurant_Distance_KM": float(rider_distance),

        "Order_Hour": order_datetime.hour,
        "Order_Minute": order_datetime.minute,
        "Order_Weekday": order_datetime.weekday(),

        "Restaurant_Area": restaurant_area,
        "Customer_Area": customer_area,

        "Traffic_Level": traffic,
        "Weather": weather,

        "Rider_Availability_At_Assignment": rider_availability
    }

    return features


# --------------------------------------------------
# PREDICT DELIVERY TIME
# --------------------------------------------------

def predict_delivery(features, customer_deadline):

    model = load_model()

    interval_radius = load_interval_radius()

    # DictVectorizer pipeline accepts a list of dictionaries.
    predicted_time = float(
        model.predict([features])[0]
    )

    # Delivery time cannot be negative.
    predicted_time = max(0.0, predicted_time)

    lower_time = max(
        0.0, predicted_time - interval_radius
    )

    upper_time = predicted_time + interval_radius

    # --------------------------------------------------
    # DEADLINE RISK ASSESSMENT
    # --------------------------------------------------

    deadline = float(customer_deadline)

    if lower_time > deadline:
        risk = "HIGH"
        explanation = (
            "Even the lower end of the prediction interval "
            "exceeds the customer's deadline."
        )

    elif upper_time <= deadline:
        risk = "LOW"
        explanation = (
            "The upper end of the prediction interval "
            "is within the customer's deadline."
        )

    else:
        risk = "MODERATE / UNCERTAIN"
        explanation = (
            "The prediction interval crosses the customer's "
            "deadline. A late delivery is possible."
        )

    results = {
        "predicted_delivery_time": round(predicted_time, 2),
        "lower_prediction": round(lower_time, 2),
        "upper_prediction": round(upper_time, 2),
        "interval_radius": round(interval_radius, 2),
        "customer_deadline": deadline,
        "deadline_risk": risk,
        "explanation": explanation
    }

    return results


# --------------------------------------------------
# TEST THE PREDICTION MODULE
# --------------------------------------------------

if __name__ == "__main__":

    sample_order = prepare_order(
        order_date="2026-11-13",
        order_time="19:30",

        restaurant_area="Indiranagar",
        customer_area="Koramangala",

        distance_km=5.5,
        preparation_time=18,

        traffic="High",
        weather="Clear",

        restaurant_latitude=12.9784,
        restaurant_longitude=77.6408,

        customer_latitude=12.9352,
        customer_longitude=77.6245,

        rider_distance=2.0,
        rider_availability="Available"
    )

    result = predict_delivery(
        sample_order,
        customer_deadline=60
    )

    print("\n========== DELIVERY PREDICTION ==========")

    print(
        "Predicted Delivery Time:",
        result["predicted_delivery_time"], "minutes"
    )

    print(
        "Lower Prediction:",
        result["lower_prediction"], "minutes"
    )

    print(
        "Upper Prediction:",
        result["upper_prediction"], "minutes"
    )

    print(
        "Deadline Risk:",
        result["deadline_risk"]
    )

    print(
        "Explanation:",
        result["explanation"]
    )

    print("\n=========================================")
