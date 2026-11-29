
import os
import csv
import joblib

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

DATA_PATH = os.path.join(
    BASE_DIR, "data", "Swiggy_Zomato_Orders_Master.csv"
)

MODEL_PATH = os.path.join(
    BASE_DIR, "models", "delivery_cost_model.joblib"
)


def main():

    saved_data = joblib.load(MODEL_PATH)
    model = saved_data["model"]

    # Get one real example from the dataset.
    with open(DATA_PATH, "r", encoding="utf-8-sig", newline="") as file:
        reader = csv.DictReader(file)
        row = next(reader)

    base = {
        "Distance_KM": float(row["Distance_KM"]),
        "Food_Preparation_Time_Min": float(row["Food_Preparation_Time_Min"]),
        "Rider_To_Restaurant_Distance_KM": float(row["Rider_To_Restaurant_Distance_KM"]),
        "Estimated_Travel_Time_Min": float(row["Estimated_Travel_Time_Min"]),
        "Route_Distance_KM": float(row["Route_Distance_KM"]),
        "Batch_Size": 1.0,
        "Traffic_Level": row["Traffic_Level"],
        "Weather": row["Weather"],
        "Rider_Availability_At_Assignment": row["Rider_Availability_At_Assignment"]
    }

    print("\n========== COST SENSITIVITY TEST ==========")

    print("\nBase route distance:", base["Route_Distance_KM"], "KM")

    # --------------------------------------------------
    # TEST 1: BATCH SIZE
    # --------------------------------------------------

    print("\n========== BATCH SIZE IMPACT ==========")

    for batch_size in [1, 2, 3]:

        scenario = base.copy()
        scenario["Batch_Size"] = float(batch_size)

        prediction = float(model.predict([scenario])[0])

        print(
            f"Batch size {batch_size}: "
            f"Rs. {prediction:.2f}"
        )

    # --------------------------------------------------
    # TEST 2: TRAFFIC
    # --------------------------------------------------

    print("\n========== TRAFFIC IMPACT ==========")

    for traffic in ["Low", "Medium", "High"]:

        scenario = base.copy()
        scenario["Traffic_Level"] = traffic

        prediction = float(model.predict([scenario])[0])

        print(
            f"{traffic} traffic: "
            f"Rs. {prediction:.2f}"
        )

    # --------------------------------------------------
    # TEST 3: WEATHER
    # --------------------------------------------------

    print("\n========== WEATHER IMPACT ==========")

    for weather in ["Clear", "Cloudy", "Rainy"]:

        scenario = base.copy()
        scenario["Weather"] = weather

        prediction = float(model.predict([scenario])[0])

        print(
            f"{weather}: "
            f"Rs. {prediction:.2f}"
        )

    print("\n========== TEST COMPLETE ==========")


if __name__ == "__main__":
    main()
