
# ==============================================
# ZIPPTO NIGHT OWL ANALYTICS
# QUESTIONS 1 TO 5
# ==============================================

import pandas as pd
import numpy as np
import os

# ----------------------------------------------
# 1. LOAD CLEANED DATA
# ----------------------------------------------

os.makedirs("outputs", exist_ok=True)

orders = pd.read_csv("outputs/cleaned_transactions.csv")
delivered = pd.read_csv("outputs/delivered_orders.csv")
refunds = pd.read_csv("outputs/refunds.csv")

# Convert saved timestamps back to IST

for df in [orders, delivered, refunds]:

    df["created_at"] = pd.to_datetime(
        df["created_at"],
        utc=True
    ).dt.tz_convert("Asia/Kolkata")


# ----------------------------------------------
# 2. FILTER DELIVERED ORDERS
# ----------------------------------------------

delivered = delivered[
    delivered["status"] == "DELIVERED"
].copy()

# Launch date

launch_date = pd.Timestamp(
    "2026-09-28",
    tz="Asia/Kolkata"
)

since_launch = delivered[
    delivered["created_at"] >= launch_date
].copy()


# ----------------------------------------------
# 3. IDENTIFY NIGHT AND DAY ORDERS
# ----------------------------------------------

since_launch["hour"] = (
    since_launch["created_at"].dt.hour
)

since_launch["hour_band"] = np.where(
    since_launch["hour"].between(0, 3),
    "Night",
    "Day"
)

night = since_launch[
    since_launch["hour_band"] == "Night"
]

day = since_launch[
    since_launch["hour_band"] == "Day"
]


# ----------------------------------------------
# QUESTION 1
# HOW MANY DELIVERED ORDERS ARE THERE?
# ----------------------------------------------

q1 = len(delivered)

print("\nQUESTION 1")
print("Total cleaned delivered orders:", q1)


# ----------------------------------------------
# QUESTION 2
# NET GMV BY CITY SINCE LAUNCH
# ----------------------------------------------

# Refund IDs end in -R.
# Connect each refund with its original order.

refunds["original_order_id"] = refunds[
    "order_id"
].str.replace(r"-R$", "", regex=True)

# Keep refunds connected to orders since launch.

refunds_since_launch = refunds[
    refunds["original_order_id"].isin(
        since_launch["order_id"]
    )
].copy()

# Sum negative refund GMV per original order.

refund_totals = (
    refunds_since_launch
    .groupby("original_order_id")["gmv"]
    .sum()
)

# Attach refunds to original delivered orders.

city_data = since_launch.copy()

city_data["refund_gmv"] = (
    city_data["order_id"]
    .map(refund_totals)
    .fillna(0)
)

city_data["net_gmv"] = (
    city_data["gmv"] + city_data["refund_gmv"]
)

city_gmv = (
    city_data
    .groupby("city")
    .agg(
        total_gmv=("gmv", "sum"),
        refunded_gmv=("refund_gmv", "sum"),
        net_gmv=("net_gmv", "sum")
    )
    .sort_values("net_gmv", ascending=False)
)

print("\nQUESTION 2")
print("Net GMV by city:")
print(city_gmv.round(2))


# ----------------------------------------------
# QUESTION 3
# NIGHT ORDER SHARE
# ----------------------------------------------

total_orders = len(since_launch)

night_orders = len(night)

night_share = (
    night_orders / total_orders * 100
    if total_orders > 0 else 0
)

print("\nQUESTION 3")
print("Total orders since launch:", total_orders)
print("Night orders:", night_orders)
print("Night order share:", round(night_share, 2), "%")


# ----------------------------------------------
# QUESTION 4
# AVERAGE ORDER VALUE
# ----------------------------------------------

night_aov = night["gmv"].mean()

day_aov = day["gmv"].mean()

print("\nQUESTION 4")
print("Night average order value:", round(night_aov, 2))
print("Day average order value:", round(day_aov, 2))


# ----------------------------------------------
# QUESTION 5
# ON-TIME DELIVERY PERCENTAGE
# ----------------------------------------------

night_on_time = (
    night["delivered_minutes"] <= night["promised_minutes"]
)

day_on_time = (
    day["delivered_minutes"] <= day["promised_minutes"]
)

night_ontime_percent = (
    night_on_time.mean() * 100
)

day_ontime_percent = (
    day_on_time.mean() * 100
)

print("\nQUESTION 5")
print(
    "Night on-time percentage:",
    round(night_ontime_percent, 2), "%"
)

print(
    "Day on-time percentage:",
    round(day_ontime_percent, 2), "%"
)


# ----------------------------------------------
# 6. CREATE ANSWER TABLE
# ----------------------------------------------

answer_table = pd.DataFrame({

    "Question": [
        1, 2, 3, 4, 5
    ],

    "Business Question": [
        "Total cleaned delivered orders",
        "Net GMV by city since launch",
        "Night order share since launch",
        "Average order value of night and day",
        "On-time percentage of night and day"
    ],

    "Query / Calculation": [
        "Count cleaned delivered order rows",
        "SUM(delivered GMV + linked negative refunds) GROUP BY city",
        "Night orders / total delivered orders since launch * 100",
        "Mean GMV grouped by night and day",
        "Count(delivered_minutes <= promised_minutes) / total orders * 100"
    ],

    "Result": [
        str(q1),
        city_gmv.round(2).to_dict("index"),
        round(night_share, 2),
        {
            "Night AOV": round(night_aov, 2),
            "Day AOV": round(day_aov, 2)
        },
        {
            "Night on-time %": round(night_ontime_percent, 2),
            "Day on-time %": round(day_ontime_percent, 2)
        }
    ]
})

answer_table.to_csv(
    "outputs/answers_1_to_5.csv",
    index=False
)

# Save city results separately

city_gmv.to_csv(
    "outputs/city_net_gmv.csv"
)

# Save night and day results

hour_summary = pd.DataFrame({

    "Hour Band": ["Night", "Day"],

    "Orders": [
        len(night),
        len(day)
    ],

    "Average GMV": [
        night_aov,
        day_aov
    ],

    "On-Time Percentage": [
        night_ontime_percent,
        day_ontime_percent
    ]

})

hour_summary.to_csv(
    "outputs/night_day_summary.csv",
    index=False
)


# ----------------------------------------------
# 7. FINAL MESSAGE
# ----------------------------------------------

print("\n====================================")
print("QUESTIONS 1 TO 5 COMPLETED")
print("====================================")

print("\nAnswer Table:")
print(answer_table.to_string(index=False))

print("\nFiles saved inside outputs folder:")
print("1. answers_1_to_5.csv")
print("2. city_net_gmv.csv")
print("3. night_day_summary.csv")

print("\nBusiness analysis completed successfully!")
