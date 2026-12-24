
import pandas as pd
import numpy as np

# -----------------------------------------
# 1. LOAD DATA
# -----------------------------------------

orders = pd.read_csv(
    "outputs/delivered_orders_since_launch.csv"
)

experiment = pd.read_csv(
    "experiment_assignment.csv"
)

rider_cost = pd.read_csv(
    "cost_rider_by_hour.csv"
)

# Convert timestamps to IST
orders["created_at"] = pd.to_datetime(
    orders["created_at"], utc=True
).dt.tz_convert("Asia/Kolkata")

# -----------------------------------------
# 2. SELECT NIGHT ORDERS (00:00-03:59)
# -----------------------------------------

orders["hour"] = orders["created_at"].dt.hour

night_orders = orders[
    orders["hour"].between(0, 3)
].copy()

# -----------------------------------------
# 3. MERGE EXPERIMENT GROUPS
# -----------------------------------------

night_orders = night_orders.merge(
    experiment[["customer_id", "experiment_group"]],
    on="customer_id",
    how="inner"
)

# Include every assigned customer,
# even customers with zero night orders.
user_data = experiment[
    ["customer_id", "experiment_group"]
].copy()

night_counts = (
    night_orders.groupby("customer_id")
    .size()
    .reset_index(name="night_orders")
)

user_data = user_data.merge(
    night_counts,
    on="customer_id",
    how="left"
)

user_data["night_orders"] = (
    user_data["night_orders"].fillna(0)
)

user_data["night_converted"] = (
    user_data["night_orders"] > 0
).astype(int)

# -----------------------------------------
# 4. QUESTION 12
# NIGHT ORDERS PER ASSIGNED USER
# -----------------------------------------

summary = user_data.groupby(
    "experiment_group"
).agg(
    assigned_users=("customer_id", "count"),
    customers_with_night_orders=("night_converted", "sum"),
    total_night_orders=("night_orders", "sum"),
    night_orders_per_user=("night_orders", "mean"),
    night_conversion_percent=("night_converted", "mean")
)

summary["night_conversion_percent"] *= 100

free_delivery_rate = summary.loc[
    "free_delivery", "night_orders_per_user"
]

control_rate = summary.loc[
    "control", "night_orders_per_user"
]

lift = (
    (free_delivery_rate - control_rate)
    / control_rate * 100
    if control_rate != 0 else np.nan
)

print("\nQUESTION 12")
print("EXPERIMENT RESULTS")
print(summary.round(4))

print("\nFree delivery night orders per assigned user:",
      round(free_delivery_rate, 4))

print("Control night orders per assigned user:",
      round(control_rate, 4))

print("Percentage lift:", round(lift, 2), "%")

# -----------------------------------------
# 5. AOV AND CONTRIBUTION MARGIN
# -----------------------------------------

night_orders = night_orders.merge(
    rider_cost,
    left_on="hour",
    right_on="hour",
    how="left"
)

night_orders["net_revenue"] = (
    (night_orders["gmv"] - night_orders["discount"]) * 0.22
    + night_orders["delivery_fee"]
)

night_orders["variable_contribution"] = (
    night_orders["net_revenue"]
    - night_orders["rider_cost_per_order"]
    - 7.0
)

order_metrics = night_orders.groupby(
    "experiment_group"
).agg(
    night_order_count=("order_id", "count"),
    average_order_value=("gmv", "mean"),
    average_variable_contribution=(
        "variable_contribution", "mean"
    )
)

print("\nAOV AND VARIABLE CONTRIBUTION")
print(order_metrics.round(2))

# -----------------------------------------
# 6. BOOTSTRAP CONFIDENCE INTERVAL
# -----------------------------------------

# Compare night orders per assigned user.
# Resample customers, not individual orders.

rng = np.random.default_rng(42)

free_values = user_data.loc[
    user_data["experiment_group"] == "free_delivery",
    "night_orders"
].to_numpy()

control_values = user_data.loc[
    user_data["experiment_group"] == "control",
    "night_orders"
].to_numpy()

differences = []

for i in range(2000):
    free_sample = rng.choice(
        free_values, size=len(free_values), replace=True
    )

    control_sample = rng.choice(
        control_values, size=len(control_values), replace=True
    )

    differences.append(
        free_sample.mean() - control_sample.mean()
    )

lower = np.percentile(differences, 2.5)
upper = np.percentile(differences, 97.5)

print("\n95% BOOTSTRAP CONFIDENCE INTERVAL")
print("Difference in night orders per user:")
print(round(lower, 5), "to", round(upper, 5))

if lower > 0 or upper < 0:
    print("The confidence interval does not include zero.")
else:
    print("The confidence interval includes zero.")

# -----------------------------------------
# 7. SAVE RESULTS
# -----------------------------------------

summary.to_csv(
    "outputs/experiment_summary.csv"
)

order_metrics.to_csv(
    "outputs/experiment_order_metrics.csv"
)

user_data.to_csv(
    "outputs/experiment_user_level.csv",
    index=False
)

weekly = night_orders.copy()

weekly["week"] = (
    weekly["created_at"].dt.to_period("W").astype(str)
)

weekly_summary = weekly.groupby(
    ["week", "experiment_group"]
).agg(
    night_orders=("order_id", "count"),
    customers=("customer_id", "nunique")
).reset_index()

weekly_summary.to_csv(
    "outputs/experiment_weekly_trend.csv",
    index=False
)

print("\nEXPERIMENT ANALYSIS COMPLETED")
print("Files saved in outputs folder.")
