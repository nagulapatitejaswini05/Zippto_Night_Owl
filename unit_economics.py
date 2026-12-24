
# ==================================================
# ZIPPTO NIGHT OWL ANALYTICS
# QUESTIONS 6 TO 9
# UNIT ECONOMICS AND CUSTOMER ANALYSIS
# ==================================================

import pandas as pd
import numpy as np
import json
import os

# --------------------------------------------------
# 1. LOAD DATA
# --------------------------------------------------

os.makedirs("outputs", exist_ok=True)

orders = pd.read_csv("outputs/cleaned_transactions.csv")
stores = pd.read_csv("stores.csv")
rider_cost = pd.read_csv("cost_rider_by_hour.csv")

with open("cost_sheet.json", "r") as file:
    costs = json.load(file)

print("DATA LOADED SUCCESSFULLY")


# --------------------------------------------------
# 2. PREPARE CLEANED DELIVERED ORDERS
# --------------------------------------------------

orders["created_at"] = pd.to_datetime(
    orders["created_at"],
    utc=True
).dt.tz_convert("Asia/Kolkata")

delivered = orders[
    orders["status"] == "DELIVERED"
].copy()

launch_date = pd.Timestamp(
    "2026-09-28",
    tz="Asia/Kolkata"
)

since_launch = delivered[
    delivered["created_at"] >= launch_date
].copy()

since_launch["hour"] = (
    since_launch["created_at"].dt.hour
)

since_launch["hour_band"] = np.where(
    since_launch["hour"].between(0, 3),
    "Night",
    "Day"
)

print("Delivered orders since launch:", len(since_launch))


# --------------------------------------------------
# 3. STANDARDIZE STORE CITY NAMES
# --------------------------------------------------

def clean_city(city):

    city = str(city).strip().lower()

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

    return city_mapping.get(city, city.title())


stores["city"] = stores["city"].apply(clean_city)


# --------------------------------------------------
# QUESTION 6
# CONTRIBUTION MARGIN PER ORDER
# --------------------------------------------------

print("\nQUESTION 6")
print("CONTRIBUTION MARGIN ANALYSIS")

gross_margin = costs["gross_margin_on_goods"]

packaging_cost = costs["packaging_cost_per_order"]

night_store_cost = costs[
    "night_store_cost_per_store_per_night_inr"
]

# Calculate net revenue

since_launch["net_revenue"] = (
    (since_launch["gmv"] - since_launch["discount"])
    * gross_margin
    + since_launch["delivery_fee"]
)

# Attach rider cost using order hour

since_launch = since_launch.merge(
    rider_cost,
    on="hour",
    how="left"
)

if since_launch["rider_cost_per_order"].isna().any():
    raise ValueError("Missing rider cost for some order hours.")

# Calculate variable costs

since_launch["packaging_cost"] = packaging_cost

since_launch["variable_contribution"] = (
    since_launch["net_revenue"]
    - since_launch["rider_cost_per_order"]
    - since_launch["packaging_cost"]
)

# --------------------------------------------------
# Calculate all night-enabled store-night costs
# --------------------------------------------------

# UPDATED LINE: Use the latest date from all orders

last_order_date = orders["created_at"].max().date()

number_of_nights = len(
    pd.date_range(
        start=launch_date.date(),
        end=last_order_date,
        freq="D"
    )
)

night_enabled_stores = stores[
    stores["night_enabled"].astype(bool)
].copy()

store_counts_by_city = (
    night_enabled_stores
    .groupby("city")
    .size()
)

night_store_cost_by_city = (
    store_counts_by_city
    * number_of_nights
    * night_store_cost
)

total_night_store_cost = (
    night_enabled_stores.shape[0]
    * number_of_nights
    * night_store_cost
)

print("Night-enabled stores:", len(night_enabled_stores))
print("Calendar nights since launch:", number_of_nights)
print("Total night store cost: Rs.", round(total_night_store_cost, 2))


# --------------------------------------------------
# Overall night and day contribution margin
# --------------------------------------------------

band_summary = (
    since_launch
    .groupby("hour_band")
    .agg(
        orders=("order_id", "count"),
        GMV=("gmv", "sum"),
        discounts=("discount", "sum"),
        delivery_fees=("delivery_fee", "sum"),
        net_revenue=("net_revenue", "sum"),
        rider_cost=("rider_cost_per_order", "sum"),
        packaging_cost=("packaging_cost", "sum"),
        variable_contribution=("variable_contribution", "sum")
    )
)

band_summary["night_store_cost"] = 0.0

if "Night" in band_summary.index:
    band_summary.loc["Night", "night_store_cost"] = (
        total_night_store_cost
    )

band_summary["total_contribution"] = (
    band_summary["variable_contribution"]
    - band_summary["night_store_cost"]
)

band_summary["contribution_margin_per_order"] = (
    band_summary["total_contribution"]
    / band_summary["orders"]
)

print("\nNight and Day Contribution Margin:")
print(band_summary.round(2))


# --------------------------------------------------
# Contribution margin by city and hour band
# --------------------------------------------------

city_band = (
    since_launch
    .groupby(["city", "hour_band"])
    .agg(
        orders=("order_id", "count"),
        GMV=("gmv", "sum"),
        net_revenue=("net_revenue", "sum"),
        rider_cost=("rider_cost_per_order", "sum"),
        packaging_cost=("packaging_cost", "sum"),
        variable_contribution=("variable_contribution", "sum")
    )
    .reset_index()
)

city_band["night_store_cost"] = np.where(
    city_band["hour_band"] == "Night",
    city_band["city"].map(night_store_cost_by_city).fillna(0),
    0
)

city_band["total_contribution"] = (
    city_band["variable_contribution"]
    - city_band["night_store_cost"]
)

city_band["contribution_margin_per_order"] = (
    city_band["total_contribution"]
    / city_band["orders"]
)

print("\nContribution Margin by City and Hour Band:")
print(city_band.round(2).to_string(index=False))

band_summary.to_csv(
    "outputs/contribution_margin_night_day.csv"
)

city_band.to_csv(
    "outputs/contribution_margin_city_hour.csv",
    index=False
)


# --------------------------------------------------
# QUESTION 7
# CITY WITH MOST NEGATIVE NIGHT MARGIN
# --------------------------------------------------

print("\nQUESTION 7")
print("CITY WITH MOST NEGATIVE NIGHT CONTRIBUTION MARGIN")

night_city = city_band[
    city_band["hour_band"] == "Night"
].copy()

worst_city = night_city.sort_values(
    "contribution_margin_per_order"
).iloc[0]

print("City:", worst_city["city"])

print(
    "Night contribution margin per order: Rs.",
    round(worst_city["contribution_margin_per_order"], 2)
)


# --------------------------------------------------
# QUESTION 8
# NIGHT CUSTOMER REPEAT RATE
# --------------------------------------------------

print("\nQUESTION 8")
print("NIGHT CUSTOMER REPEAT RATE")

night_orders = since_launch[
    since_launch["hour_band"] == "Night"
].copy()

night_customer_counts = (
    night_orders
    .groupby("customer_id")
    .size()
)

customers_with_night_orders = len(
    night_customer_counts
)

repeat_customers = int(
    (night_customer_counts >= 2).sum()
)

night_repeat_rate = (
    repeat_customers
    / customers_with_night_orders
    * 100
    if customers_with_night_orders > 0 else 0
)

print(
    "Customers with night orders:",
    customers_with_night_orders
)

print(
    "Customers with 2 or more night orders:",
    repeat_customers
)

print(
    "Night repeat rate:",
    round(night_repeat_rate, 2),
    "%"
)


# --------------------------------------------------
# QUESTION 9
# NIGHT AND DAY REFUND RATE
# --------------------------------------------------

print("\nQUESTION 9")
print("NIGHT AND DAY REFUND RATE")

refunds = orders[
    orders["status"] == "REFUNDED"
].copy()

# Refund order IDs end with -R

refunds["original_order_id"] = refunds[
    "order_id"
].str.replace(r"-R$", "", regex=True)

# Match refunds to delivered orders since launch.
# Use the original order's night/day category.

refund_details = refunds.merge(
    since_launch[
        ["order_id", "hour_band", "gmv"]
    ],
    left_on="original_order_id",
    right_on="order_id",
    how="inner",
    suffixes=("_refund", "_original")
)

# Refund GMV is negative, so use absolute value.

refund_details["refunded_gmv"] = (
    refund_details["gmv_refund"].abs()
)

refund_summary = (
    refund_details
    .groupby("hour_band")
    .agg(
        refunded_gmv=("refunded_gmv", "sum")
    )
)

gross_gmv = (
    since_launch
    .groupby("hour_band")["gmv"]
    .sum()
)

refund_summary["gross_gmv"] = gross_gmv

refund_summary["refund_rate_percent"] = (
    refund_summary["refunded_gmv"]
    / refund_summary["gross_gmv"]
    * 100
)

print("\nRefund Rate:")
print(refund_summary.round(2))


# --------------------------------------------------
# 10. SAVE QUESTION 6 TO 9 ANSWERS
# --------------------------------------------------

answer_table = pd.DataFrame({

    "Question": [6, 7, 8, 9],

    "Business Question": [
        "Contribution margin per order for night and day",
        "City with most negative night contribution margin",
        "Night customer repeat rate",
        "Night and day refund rate"
    ],

    "Query / Calculation": [
        "((GMV - discount) * 22% + delivery fee - rider cost - packaging cost - night store cost) / orders",
        "City-wise night contribution after all city night store costs divided by night orders",
        "Customers with 2 or more night orders / customers with at least 1 night order * 100",
        "Absolute linked refunded GMV / delivered GMV * 100"
    ],

    "Result": [
        band_summary[
            "contribution_margin_per_order"
        ].round(2).to_dict(),

        {
            "City": worst_city["city"],
            "Margin": round(
                worst_city["contribution_margin_per_order"],
                2
            )
        },

        round(night_repeat_rate, 2),

        refund_summary[
            "refund_rate_percent"
        ].round(2).to_dict()
    ]

})

answer_table.to_csv(
    "outputs/answers_6_to_9.csv",
    index=False
)

night_customer_counts.to_csv(
    "outputs/night_customer_order_counts.csv"
)

refund_summary.to_csv(
    "outputs/refund_rate_summary.csv"
)


# --------------------------------------------------
# 11. FINAL OUTPUT
# --------------------------------------------------

print("\n========================================")
print("QUESTIONS 6 TO 9 COMPLETED")
print("========================================")

print("\nFINAL ANSWER TABLE")
print(answer_table.to_string(index=False))

print("\nFiles saved:")
print("1. contribution_margin_night_day.csv")
print("2. contribution_margin_city_hour.csv")
print("3. answers_6_to_9.csv")
print("4. night_customer_order_counts.csv")
print("5. refund_rate_summary.csv")

print("\nUnit economics analysis completed!")
