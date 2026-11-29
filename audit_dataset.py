
import csv
from pathlib import Path
from collections import Counter

DATA_FILE = Path(__file__).parent / "data" / "Swiggy_Zomato_Orders_Master.csv"


def main():
    if not DATA_FILE.exists():
        print("ERROR: Dataset not found!")
        print("Expected location:", DATA_FILE)
        return

    with open(DATA_FILE, "r", encoding="utf-8-sig", newline="") as file:
        reader = csv.DictReader(file)
        rows = list(reader)
        columns = reader.fieldnames

    print("\n========== DATASET AUDIT ==========")
    print("Total records:", len(rows))
    print("Total columns:", len(columns))
    print("\nCOLUMNS:")
    for column in columns:
        print("-", column)

    missing = {
        col: sum(1 for row in rows if not row.get(col, "").strip())
        for col in columns
    }

    print("\nMISSING VALUES:")
    for col, count in missing.items():
        if count:
            print(col, ":", count)

    if not any(missing.values()):
        print("No missing values found.")

    order_ids = [row["Order_ID"] for row in rows]
    print("\nDuplicate order IDs:", len(order_ids) - len(set(order_ids)))

    dates = [row["Order_Date"] for row in rows]
    print("Date range:", min(dates), "to", max(dates))

    late_count = 0
    mismatch_count = 0
    batch_counts = Counter()
    cost_errors = 0

    for row in rows:
        actual = float(row["Actual_Delivery_Time_Min"])
        deadline = float(row["Customer_Deadline_Min_After_Order"])

        actual_late = int(actual > deadline)
        stored_late = int(row["Late_Delivery"])

        late_count += actual_late
        mismatch_count += actual_late != stored_late

        batch_counts[int(row["Batch_Size"])] += 1

        cost = (
            float(row["Fuel_Cost_INR"])
            + float(row["Maintenance_Cost_INR"])
            + float(row["Rider_Payment_INR"])
        )

        if abs(cost - float(row["Total_Operating_Cost_INR"])) > 0.02:
            cost_errors += 1

    print("\nDELIVERY ANALYSIS")
    print("Actual late deliveries:", late_count)
    print("Incorrect stored late labels:", mismatch_count)
    print("Batch size distribution:", dict(batch_counts))
    print("Cost calculation inconsistencies:", cost_errors)

    print("\nTARGET VARIABLE")
    times = [float(row["Actual_Delivery_Time_Min"]) for row in rows]
    print("Minimum:", min(times), "minutes")
    print("Maximum:", max(times), "minutes")
    print("Average:", round(sum(times) / len(times), 2), "minutes")

    print("\nAudit completed successfully.")


if __name__ == "__main__":
    main()
