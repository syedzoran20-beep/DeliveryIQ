
import os
import csv
import math
from collections import defaultdict

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

DATA_PATH = os.path.join(
    BASE_DIR, "data", "Swiggy_Zomato_Orders_Master.csv"
)


def correlation(x, y):

    n = len(x)

    mean_x = sum(x) / n
    mean_y = sum(y) / n

    numerator = sum(
        (a - mean_x) * (b - mean_y)
        for a, b in zip(x, y)
    )

    denominator_x = sum((a - mean_x) ** 2 for a in x)
    denominator_y = sum((b - mean_y) ** 2 for b in y)

    denominator = math.sqrt(denominator_x * denominator_y)

    if denominator == 0:
        return 0.0

    return numerator / denominator


def main():

    rows = []

    with open(DATA_PATH, "r", encoding="utf-8-sig", newline="") as file:

        reader = csv.DictReader(file)

        for row in reader:

            rows.append({
                "route": float(row["Route_Distance_KM"]),
                "distance": float(row["Distance_KM"]),
                "cost": float(row["Total_Operating_Cost_INR"]),
                "fuel": float(row["Fuel_Cost_INR"]),
                "maintenance": float(row["Maintenance_Cost_INR"]),
                "payment": float(row["Rider_Payment_INR"]),
                "batch": int(float(row["Batch_Size"]))
            })

    print("\n========== COST RELATIONSHIP ANALYSIS ==========")

    print("\nTotal records:", len(rows))

    # --------------------------------------------------
    # CORRELATIONS
    # --------------------------------------------------

    target = [r["cost"] for r in rows]

    print("\n========== CORRELATION WITH TOTAL COST ==========")

    for column in [
        "route",
        "distance",
        "fuel",
        "maintenance",
        "payment"
    ]:

        values = [r[column] for r in rows]

        print(
            f"{column}: {correlation(values, target):.5f}"
        )

    # --------------------------------------------------
    # COST PER ROUTE KM
    # --------------------------------------------------

    print("\n========== COST PER ROUTE KILOMETRE ==========")

    ratios = [
        r["cost"] / r["route"]
        for r in rows
        if r["route"] > 0
    ]

    print("Average cost per route KM: Rs.", round(
        sum(ratios) / len(ratios), 3
    ))

    print("Minimum cost per route KM: Rs.", round(
        min(ratios), 3
    ))

    print("Maximum cost per route KM: Rs.", round(
        max(ratios), 3
    ))

    # --------------------------------------------------
    # COST COMPONENT ANALYSIS
    # --------------------------------------------------

    print("\n========== COST COMPONENTS ==========")

    for column in ["fuel", "maintenance", "payment"]:

        values = [r[column] for r in rows]

        print(
            f"{column} average: Rs. {sum(values) / len(values):.2f}"
        )

    # --------------------------------------------------
    # BATCH SIZE ANALYSIS
    # --------------------------------------------------

    print("\n========== BATCH SIZE ANALYSIS ==========")

    groups = defaultdict(list)

    for r in rows:
        groups[r["batch"]].append(r)

    for batch in sorted(groups):

        group = groups[batch]

        average_cost = sum(
            r["cost"] for r in group
        ) / len(group)

        average_route = sum(
            r["route"] for r in group
        ) / len(group)

        average_distance = sum(
            r["distance"] for r in group
        ) / len(group)

        print(f"\nBatch size: {batch}")
        print("Records:", len(group))
        print("Average operating cost: Rs.", round(average_cost, 2))
        print("Average route distance:", round(average_route, 2), "KM")
        print("Average order distance:", round(average_distance, 2), "KM")

    # --------------------------------------------------
    # FINAL CHECK
    # --------------------------------------------------

    print("\n========== ANALYSIS COMPLETE ==========")


if __name__ == "__main__":
    main()
