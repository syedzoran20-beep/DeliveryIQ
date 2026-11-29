
import os
import csv
from collections import defaultdict

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

DATA_PATH = os.path.join(
    BASE_DIR, "data", "Swiggy_Zomato_Orders_Master.csv"
)


def main():

    batches = defaultdict(list)

    with open(DATA_PATH, "r", encoding="utf-8-sig", newline="") as file:
        reader = csv.DictReader(file)

        for row in reader:
            try:
                batches[row["Batch_ID"]].append({
                    "order_id": row["Order_ID"],
                    "batch_size": int(row["Batch_Size"]),
                    "order_distance": float(row["Distance_KM"]),
                    "route_distance": float(row["Route_Distance_KM"]),
                    "cost": float(row["Total_Operating_Cost_INR"])
                })
            except (ValueError, TypeError, KeyError):
                continue

    print("\n========== BATCH ROUTE AUDIT ==========")

    print("Unique batch IDs:", len(batches))

    actual_groups = 0
    inconsistent_groups = 0

    for batch_id, orders in batches.items():

        if len(orders) > 1:
            actual_groups += 1

            sizes = {order["batch_size"] for order in orders}

            if len(sizes) != 1 or len(orders) != orders[0]["batch_size"]:
                inconsistent_groups += 1

            print(f"\nBatch ID: {batch_id}")
            print("Orders:", len(orders))
            print("Declared batch sizes:", sorted(sizes))
            print(
                "Combined order distance:",
                round(sum(o["order_distance"] for o in orders), 2),
                "KM"
            )
            print(
                "Recorded route distance:",
                [o["route_distance"] for o in orders]
            )
            print(
                "Recorded operating costs:",
                [round(o["cost"], 2) for o in orders]
            )

    print("\n========== SUMMARY ==========")
    print("Groups containing multiple records:", actual_groups)
    print("Potentially inconsistent groups:", inconsistent_groups)
    print("Total batch IDs:", len(batches))

    print("\n========== AUDIT COMPLETE ==========")


if __name__ == "__main__":
    main()
