
# ==========================================
# ZIPPTO NIGHT OWL ANALYTICS PROJECT
# STEP 1: DATA LOADING AND DATA CLEANING
# ==========================================

import pandas as pd
import numpy as np
import json
import os

# ------------------------------------------
# 1. CREATE OUTPUT FOLDER
# ------------------------------------------

os.makedirs("outputs", exist_ok=True)

# ------------------------------------------
# 2. LOAD ALL DATASETS
# ------------------------------------------

orders = pd.read_csv("orders.csv")
customers = pd.read_csv("customers.csv")
stores = pd.read_csv("stores.csv")
riders = pd.read_csv("riders.csv")
experiment = pd.read_csv("experiment_assignment.csv")
rider_cost = pd.read_csv("cost_rider_by_hour.csv")

with open("cost_sheet.json", "r") as file:
    costs = json.load(file)

print("DATASETS LOADED SUCCESSFULLY")

# ------------------------------------------
# 3. CHECK RAW DATA
# ------------------------------------------

raw_orders = orders.copy()

print("\nRAW DATA INFORMATION")
print("--------------------")
print("Total raw order rows:", len(orders))
print("Total customers:", len(customers))
print("Total stores:", len(stores))
print("Total riders:", len(riders))

# ------------------------------------------
# 4. COUNT UTC TIMESTAMPS
# ------------------------------------------

utc_mask = orders["created_at"].astype(str).str.endswith("Z")

utc_rows = int(utc_mask.sum())

print("\nUTC TIMESTAMP ROWS:", utc_rows)

# ------------------------------------------
# 5. CONVERT ALL TIMESTAMPS TO IST
# ------------------------------------------

def convert_to_ist(value):

    value = str(value).strip()

    if value.endswith("Z"):

        timestamp = pd.to_datetime(
            value,
            utc=True
        )

        return timestamp.tz_convert("Asia/Kolkata")

    else:

        timestamp = pd.to_datetime(value)

        return timestamp.tz_localize(
            "Asia/Kolkata"
        )


orders["created_at"] = orders["created_at"].apply(
    convert_to_ist
)

print("\nAll timestamps converted to IST.")

# ------------------------------------------
# 6. REMOVE DUPLICATE ORDER ROWS
# ------------------------------------------

duplicate_rows = int(
    orders["order_id"].duplicated().sum()
)

print("\nDUPLICATE ORDER ROWS:", duplicate_rows)

# Prefer app records when the same order
# appears in both source systems.

orders["source_priority"] = orders[
    "source_system"
].map({
    "app": 0,
    "legacy_pos": 1
})

orders = orders.sort_values(
    "source_priority"
)

orders = orders.drop_duplicates(
    subset="order_id",
    keep="first"
)

orders = orders.drop(
    columns=["source_priority"]
)

print("Rows after duplicate removal:", len(orders))

# ------------------------------------------
# 7. REMOVE TEST ORDERS
# ------------------------------------------

test_rows = int(orders["is_test"].sum())

orders = orders[
    orders["is_test"] == False
].copy()

print("\nTEST ORDERS REMOVED:", test_rows)
print("Rows after removing test orders:", len(orders))

# ------------------------------------------
# 8. STANDARDIZE CITY SPELLINGS
# ------------------------------------------

city_mapping = {

    "bengaluru": "Bengaluru",
    "bangalore": "Bengaluru",
    "blr": "Bengaluru",

    "mumbai": "Mumbai",
    "bombay": "Mumbai",

    "gurugram": "Gurugram",
    "gurgaon": "Gurugram",

    "hyderabad": "Hyderabad",
    "hyd": "Hyderabad"
}


def clean_city(city):

    city = str(city).strip().lower()

    return city_mapping.get(
        city,
        city.title()
    )


orders["city"] = orders["city"].apply(clean_city)

customers["city"] = customers["city"].apply(clean_city)
stores["city"] = stores["city"].apply(clean_city)
riders["city"] = riders["city"].apply(clean_city)

print("\nCITY SPELLINGS STANDARDIZED")
print(orders["city"].value_counts())

# ------------------------------------------
# 9. SEPARATE DELIVERED AND REFUNDED ORDERS
# ------------------------------------------

delivered_orders = orders[
    orders["status"] == "DELIVERED"
].copy()

refunds = orders[
    orders["status"] == "REFUNDED"
].copy()

cancelled_orders = orders[
    orders["status"] == "CANCELLED"
].copy()

# Refund order IDs end with -R.
# Extract the original order ID.

refunds["original_order_id"] = refunds[
    "order_id"
].str.replace(r"-R$", "", regex=True)

print("\nORDER STATUS AFTER CLEANING")
print("---------------------------")

print("Delivered orders:", len(delivered_orders))
print("Refund rows:", len(refunds))
print("Cancelled orders:", len(cancelled_orders))

# ------------------------------------------
# 10. IDENTIFY NIGHT AND DAY ORDERS
# ------------------------------------------

delivered_orders["hour"] = (
    delivered_orders["created_at"].dt.hour
)

delivered_orders["order_type"] = np.where(
    delivered_orders["hour"].between(0, 3),
    "Night",
    "Day"
)

# ------------------------------------------
# 11. FILTER ORDERS SINCE LAUNCH
# ------------------------------------------

launch_date = pd.Timestamp(
    "2026-09-28",
    tz="Asia/Kolkata"
)

since_launch = delivered_orders[
    delivered_orders["created_at"] >= launch_date
].copy()

print("\nORDERS SINCE LAUNCH:", len(since_launch))

# ------------------------------------------
# 12. SAVE CLEANED DATASETS
# ------------------------------------------

orders.to_csv(
    "outputs/cleaned_transactions.csv",
    index=False
)

delivered_orders.to_csv(
    "outputs/delivered_orders.csv",
    index=False
)

refunds.to_csv(
    "outputs/refunds.csv",
    index=False
)

since_launch.to_csv(
    "outputs/delivered_orders_since_launch.csv",
    index=False
)

# ------------------------------------------
# 13. DISPLAY FINAL CLEANING SUMMARY
# ------------------------------------------

print("\n================================")
print("DATA CLEANING COMPLETED")
print("================================")

print("Raw rows:", len(raw_orders))
print("Duplicate rows removed:", duplicate_rows)
print("Test rows removed:", test_rows)
print("Cleaned transaction rows:", len(orders))
print("Delivered orders:", len(delivered_orders))
print("Refund rows:", len(refunds))
print("Cancelled orders:", len(cancelled_orders))
print("Delivered orders since launch:", len(since_launch))

print("\nCleaned datasets saved in outputs folder.")
