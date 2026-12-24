
import pandas as pd
import os

answers = [
    {
        "Question": 1,
        "Business Question": "Total cleaned delivered orders",
        "Calculation": "Count of cleaned delivered orders across all 16 weeks",
        "Result": "316,981 orders"
    },
    {
        "Question": 2,
        "Business Question": "Net GMV by city",
        "Calculation": "Delivered GMV minus linked refunded GMV",
        "Result": (
            "Bengaluru: Rs. 32,123,771.74; "
            "Mumbai: Rs. 29,164,027.49; "
            "Gurugram: Rs. 17,017,372.66; "
            "Hyderabad: Rs. 16,815,852.52"
        )
    },
    {
        "Question": 3,
        "Business Question": "Night order share",
        "Calculation": "Night delivered orders / total delivered orders since launch",
        "Result": "16.89%"
    },
    {
        "Question": 4,
        "Business Question": "Night and day average order value",
        "Calculation": "GMV / delivered orders",
        "Result": "Night: Rs. 475.08; Day: Rs. 575.30"
    },
    {
        "Question": 5,
        "Business Question": "Night and day on-time percentage",
        "Calculation": "Orders delivered within promised minutes / delivered orders",
        "Result": "Night: 80.31%; Day: 66.58%"
    },
    {
        "Question": 6,
        "Business Question": "Contribution margin per order",
        "Calculation": "Net revenue minus rider, packaging and night store costs, divided by orders",
        "Result": "Night: Rs. -22.78; Day: Rs. 97.17"
    },
    {
        "Question": 7,
        "Business Question": "City with most negative night contribution margin",
        "Calculation": "Compare city-wise night contribution margin per order",
        "Result": "Hyderabad: Rs. -53.96 per order"
    },
    {
        "Question": 8,
        "Business Question": "Night customer repeat rate",
        "Calculation": "Customers with 2+ night orders / customers with at least 1 night order",
        "Result": "85.72%"
    },
    {
        "Question": 9,
        "Business Question": "Night and day refund rate",
        "Calculation": "Absolute linked refunded GMV / delivered GMV",
        "Result": "Night: 2.72%; Day: 1.81%"
    },
    {
        "Question": 10,
        "Business Question": "Duplicate order rows removed",
        "Calculation": "Count of duplicate order IDs removed",
        "Result": "3,702 rows"
    },
    {
        "Question": 11,
        "Business Question": "Raw rows with UTC timestamps",
        "Calculation": "Count of raw created_at values ending in Z",
        "Result": "102,224 rows"
    },
    {
        "Question": 12,
        "Business Question": "Free delivery experiment impact on night orders",
        "Calculation": "Percentage lift in night orders per assigned user",
        "Result": (
            "Free delivery: 0.7467; Control: 0.6501; "
            "Lift: 14.85%; 95% CI: 0.06685 to 0.12636"
        )
    }
]

df = pd.DataFrame(answers)

os.makedirs("outputs", exist_ok=True)

df.to_csv(
    "outputs/final_12_business_answers.csv",
    index=False
)

print("\n========== FINAL ANSWERS: ALL 12 QUESTIONS ==========")
print(df.to_string(index=False))

print("\nFile saved successfully:")
print("outputs/final_12_business_answers.csv")

print("\nALL 12 BUSINESS QUESTIONS COMPILED!")
