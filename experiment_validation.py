
import pandas as pd
import numpy as np
import os

# =====================================
# 1. LOAD DATA
# =====================================

orders = pd.read_csv(
    "outputs/delivered_orders_since_launch.csv"
)

assignment = pd.read_csv(
    "experiment_assignment.csv"
)

customers = pd.read_csv("customers.csv")

# =====================================
# 2. CHECK CUSTOMER ASSIGNMENTS
# =====================================

print("\n========== EXPERIMENT VALIDATION ==========")

print("\n1. ASSIGNMENT QUALITY")

print("Total assignment rows:", len(assignment))

print("Unique assigned customers:",
      assignment["customer_id"].nunique())

print("Duplicate assignments:",
      assignment["customer_id"].duplicated().sum())

print("\nCustomers by experiment group:")

print(assignment["experiment_group"].value_counts())

# =====================================
# 3. CHECK CITY BALANCE
# =====================================

print("\n2. CITY BALANCE")

assignment_city = assignment.merge(
    customers[["customer_id", "city"]],
    on="customer_id",
    how="left"
)

city_balance = pd.crosstab(
    assignment_city["city"],
    assignment_city["experiment_group"]
)

print(city_balance)

# =====================================
# 4. CHECK ASSIGNMENT DATE
# =====================================

print("\n3. ASSIGNMENT DATE")

assignment["assigned_at"] = pd.to_datetime(
    assignment["assigned_at"],
    errors="coerce"
)

print("Earliest assignment:",
      assignment["assigned_at"].min())

print("Latest assignment:",
      assignment["assigned_at"].max())

# =====================================
# 5. MERGE ORDERS WITH GROUPS
# =====================================

orders["created_at"] = pd.to_datetime(
    orders["created_at"],
    errors="coerce"
)

orders = orders.dropna(subset=["created_at"])

orders["hour"] = orders["created_at"].dt.hour

night_orders = orders[
    orders["hour"].between(0, 3)
].copy()

night_orders = night_orders.merge(
    assignment[["customer_id", "experiment_group"]],
    on="customer_id",
    how="inner"
)

# =====================================
# 6. WEEKLY EXPERIMENT PERFORMANCE
# =====================================

night_orders["week"] = (
    night_orders["created_at"]
    .dt.to_period("W")
    .astype(str)
)

weekly_orders = night_orders.groupby(
    ["week", "experiment_group"]
).size().reset_index(name="night_orders")

weekly_users = assignment.groupby(
    "experiment_group"
)["customer_id"].nunique()

weekly_orders["assigned_users"] = (
    weekly_orders["experiment_group"].map(
        weekly_users
    )
)

weekly_orders["orders_per_user"] = (
    weekly_orders["night_orders"] /
    weekly_orders["assigned_users"]
)

print("\n4. WEEKLY EXPERIMENT PERFORMANCE")

print(weekly_orders.to_string(index=False))

# =====================================
# 7. EARLY VS LATER PERFORMANCE
# =====================================

print("\n5. EARLY VS LATER PERFORMANCE")

weeks = sorted(weekly_orders["week"].unique())

if len(weeks) >= 2:

    midpoint = len(weeks) // 2

    early_weeks = weeks[:midpoint]
    later_weeks = weeks[midpoint:]

    for period, selected_weeks in [
        ("Early period", early_weeks),
        ("Later period", later_weeks)
    ]:

        data = weekly_orders[
            weekly_orders["week"].isin(selected_weeks)
        ]

        summary = data.groupby(
            "experiment_group"
        )["orders_per_user"].mean()

        print("\n", period)
        print(summary)

else:
    print("Not enough weeks for comparison.")

# =====================================
# 8. SAVE VALIDATION RESULTS
# =====================================

os.makedirs("outputs", exist_ok=True)

city_balance.to_csv(
    "outputs/experiment_city_balance.csv"
)

weekly_orders.to_csv(
    "outputs/experiment_weekly_performance.csv",
    index=False
)

print("\nEXPERIMENT VALIDATION COMPLETED!")

print("Files saved inside outputs folder.")
