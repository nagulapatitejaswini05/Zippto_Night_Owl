## Zippto Night Owl – Business Analytics & Experiment Analysis

An end-to-end analytics project on a 10-minute grocery delivery business, covering profitability, customer ordering behaviour, night-time operations and a free delivery experiment.

Tools: Python, Pandas, NumPy, Matplotlib/Plotly, Streamlit, python-docx, Git

## Key Findings

| Metric | Night | Day |
| Average order value | ₹475.08 | ₹575.30 |
| Contribution margin per order | -₹22.78 | ₹97.17 |

- **Delivered orders (cleaned):** 316,981, of which 16.89% were at night
- **Weakest segment highlighted:** Hyderabad night orders, at -₹53.96 per order

## Free Delivery Experiment

- Orders per assigned user rose by **14.85%**.
- Variable contribution per order fell from **₹61.99 to ₹37.26**.

## Modules

| Module | Description |
| M1 | Data Understanding |
| M2 | Data Cleaning |
| M3 | Business Analysis (12 questions) |
| M4 | Experiment Validation |
| M5 | Streamlit Dashboard |
| M6 | CFO Recommendation Memo |
| M7 | Judgment Report (evidence, limitations, open questions) |

## Dashboard

Executive Overview, City Performance, Night vs Day, Experiment Analysis, Data Quality and Recommendations.

## Project Structure

```text
Zippto_Night_Owl/
├── data/
├── outputs/
├── final_reports/
├── dashboard.py
├── README.md
└── requirements.txt
```

## How to Run

```bash
git clone YOUR_GITHUB_REPOSITORY_URL
cd YOUR_REPOSITORY_FOLDER
pip install -r requirements.txt
python -m streamlit run dashboard.py
```
