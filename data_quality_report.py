
import pandas as pd
import os

# ==========================================
# 1. LOAD RAW AND CLEANED DATA
# ==========================================

raw = pd.read_csv("orders.csv")
cleaned = pd.read_csv("outputs/cleaned_transactions.csv")

print("\n========== DATA QUALITY REPORT ==========")

print("\n1. TOTAL ROWS")
print("Raw rows:", len(raw))
print("Cleaned rows:", len(cleaned))

# ==========================================
# 2. DUPLICATE ORDER IDS
# ==========================================

duplicate_rows = raw["order_id"].duplicated().sum()

print("\n2. DUPLICATE ROWS")
print("Duplicate rows before cleaning:", duplicate_rows)
print("Duplicate rows removed:", len(raw) - raw["order_id"].nunique())

# ==========================================
# 3. CITY NAME STANDARDISATION
# ==========================================

city_mapping = {
    "bengaluru": "Bengaluru",
    "bengaluru ": "Bengaluru",
    "bangalore": "Bengaluru",
    "blr": "Bengaluru",
    "mumbai": "Mumbai",
    "bombay": "Mumbai",
    "gurugram": "Gurugram",
    "gurgaon": "Gurugram",
    "hyderabad": "Hyderabad",
    "hyd": "Hyderabad"
}

raw_city = raw["city"].astype(str).str.strip().str.lower()

print("\n3. CITY SPELLINGS BEFORE CLEANING")
print(raw_city.value_counts().to_string())

standardised_city = raw_city.map(city_mapping)

print("\nCity values not covered by mapping:")
print(raw_city[standardised_city.isna()].value_counts().to_string())

print("\nStandardised city counts:")
print(cleaned["city"].value_counts().to_string())

# ==========================================
# 4. UTC AND IST TIMESTAMPS
# ==========================================

timestamps = raw["created_at"].astype(str).str.strip()

utc_rows = timestamps.str.endswith("Z").sum()
non_utc_rows = len(raw) - utc_rows

print("\n4. TIMESTAMP FORMAT")
print("Raw UTC timestamp rows:", utc_rows)
print("Raw timestamps without Z:", non_utc_rows)
print("Total timestamp rows:", len(raw))

# ==========================================
# 5. REFUND ROWS
# ==========================================

raw_refunds = raw[
    raw["status"].astype(str).str.upper() == "REFUNDED"
]

negative_refunds = raw[
    pd.to_numeric(raw["gmv"], errors="coerce") < 0
]

cleaned_refunds = cleaned[
    cleaned["status"].astype(str).str.upper() == "REFUNDED"
]

print("\n5. REFUND ROWS")
print("Raw REFUNDED status rows:", len(raw_refunds))
print("Raw negative GMV rows:", len(negative_refunds))
print("Cleaned REFUNDED rows:", len(cleaned_refunds))

# ==========================================
# 6. TEST ORDERS
# ==========================================

def is_test_value(value):
    return str(value).strip().lower() in [
        "true", "1", "yes", "y"
    ]

raw_test = raw["is_test"].apply(is_test_value).sum()

cleaned_test = cleaned["is_test"].apply(is_test_value).sum()

print("\n6. TEST ORDERS")
print("Raw test orders:", raw_test)
print("Test orders remaining after cleaning:", cleaned_test)

# ==========================================
# 7. DATA QUALITY SUMMARY
# ==========================================

summary = pd.DataFrame({
    "Issue": [
        "Duplicate order rows",
        "UTC timestamp rows",
        "City spelling variations",
        "Refunded status rows",
        "Negative GMV rows",
        "Test orders"
    ],
    "Rows affected before cleaning": [
        duplicate_rows,
        utc_rows,
        raw_city.nunique(),
        len(raw_refunds),
        len(negative_refunds),
        raw_test
    ],
    "Rows in cleaned transactions": [
        cleaned["order_id"].duplicated().sum(),
        "Converted to IST during cleaning",
        cleaned["city"].nunique(),
        len(cleaned_refunds),
        (pd.to_numeric(cleaned["gmv"], errors="coerce") < 0).sum(),
        cleaned_test
    ]
})

os.makedirs("outputs", exist_ok=True)

summary.to_csv(
    "outputs/data_quality_summary.csv",
    index=False
)

print("\n7. FINAL DATA QUALITY SUMMARY")
print(summary.to_string(index=False))

print("\nData quality report saved:")
print("outputs/data_quality_summary.csv")

print("\nDATA QUALITY ANALYSIS COMPLETED")
