import csv
import os
from collections import Counter

BASE_DIR = os.path.dirname(
    os.path.dirname(os.path.abspath(__file__))
)

DATA_PATH = os.path.join(
    BASE_DIR,
    "data",
    "Swiggy_Zomato_Orders_Master.csv"
)

with open(DATA_PATH, "r", encoding="utf-8-sig") as file:
    reader = csv.DictReader(file)
    records = list(reader)

print("\n========== DATASET QUALITY REPORT ==========")

print("Total records:", len(records))
print("Total columns:", len(records[0]))

print("\n========== MISSING VALUES ==========")

for column in records[0]:
    missing = sum(
        1 for row in records
        if not row[column].strip()
    )

    if missing:
        print(column, ":", missing)

print("\n========== DUPLICATE ORDER IDS ==========")

ids = [row["Order_ID"] for row in records]

print(
    "Duplicate IDs:",
    len(ids) - len(set(ids))
)

print("\n========== DELIVERY STATUS ==========")

print(Counter(
    row["On_Time_Delivery"] for row in records
))

print("\n========== BATCH SIZE DISTRIBUTION ==========")

print(Counter(
    row["Batch_Size"] for row in records
))

print("\n========== DATE RANGE ==========")

dates = sorted(row["Order_Date"] for row in records)

print("First date:", dates[0])
print("Last date:", dates[-1])

print("\n========== COST COMPONENT CHECK ==========")

mismatches = 0

for row in records:
    calculated = (
        float(row["Fuel_Cost_INR"])
        + float(row["Maintenance_Cost_INR"])
        + float(row["Rider_Payment_INR"])
    )

    actual = float(row["Total_Operating_Cost_INR"])

    if abs(calculated - actual) > 0.02:
        mismatches += 1

print("Cost calculation mismatches:", mismatches)

print("\nDataset inspection completed.")