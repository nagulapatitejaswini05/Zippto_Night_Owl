
import csv
from pathlib import Path
from datetime import datetime
from docx import Document
from docx.shared import Inches, Pt
from docx.enum.text import WD_ALIGN_PARAGRAPH

# --------------------------------------------------
# PROJECT PATHS
# --------------------------------------------------

PROJECT_DIR = Path(__file__).resolve().parent.parent
OUTPUT_DIR = PROJECT_DIR / "outputs"
REPORT_DIR = Path(__file__).resolve().parent

REPORT_PATH = REPORT_DIR / "M7_j_report.docx"

# --------------------------------------------------
# LOAD CSV FILES
# --------------------------------------------------

def load_csv(filename):
    file_path = OUTPUT_DIR / filename

    if not file_path.exists():
        print(f"WARNING: File not found: {filename}")
        return []

    with open(file_path, "r", encoding="utf-8-sig", newline="") as file:
        return list(csv.DictReader(file))


business_answers = load_csv("final_12_business_answers.csv")
data_quality = load_csv("data_quality_summary.csv")
experiment_summary = load_csv("experiment_summary.csv")
weekly_trend = load_csv("experiment_weekly_trend.csv")
experiment_assignment = load_csv("experiment_assignment.csv")
cleaned_transactions = load_csv("cleaned_transactions.csv")

# --------------------------------------------------
# DOCUMENT SETUP
# --------------------------------------------------

doc = Document()

section = doc.sections[0]
section.top_margin = Inches(0.7)
section.bottom_margin = Inches(0.7)
section.left_margin = Inches(0.8)
section.right_margin = Inches(0.8)

styles = doc.styles
styles["Normal"].font.name = "Arial"
styles["Normal"].font.size = Pt(10)

title = doc.add_heading("ZIPTTO NIGHT OWL", 0)
title.alignment = WD_ALIGN_PARAGRAPH.CENTER

subtitle = doc.add_paragraph("M7 – AI Judgment Report")
subtitle.alignment = WD_ALIGN_PARAGRAPH.CENTER

date_paragraph = doc.add_paragraph(
    f"Generated on: {datetime.now().strftime('%d %B %Y')}"
)
date_paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER

doc.add_paragraph(
    "Analytical review of business performance, experiment findings, "
    "data quality, limitations, and management decisions."
)

# --------------------------------------------------
# HELPER FUNCTIONS
# --------------------------------------------------

def add_section(heading, content):
    doc.add_heading(heading, level=1)
    doc.add_paragraph(content)


def add_csv_table(title, rows, max_rows=15):
    doc.add_heading(title, level=2)

    if not rows:
        doc.add_paragraph("No records available in the source file.")
        return

    headers = list(rows[0].keys())
    table = doc.add_table(rows=1, cols=len(headers))
    table.style = "Light Shading Accent 1"

    for i, header in enumerate(headers):
        table.rows[0].cells[i].text = str(header)

    for row in rows[:max_rows]:
        cells = table.add_row().cells
        for i, header in enumerate(headers):
            cells[i].text = str(row.get(header, ""))


# --------------------------------------------------
# 1. PROJECT OVERVIEW
# --------------------------------------------------

add_section(
    "1. Project Overview",
    "This report evaluates the Zippto Night Owl business analytics project. "
    "The analysis uses cleaned transaction data, business answer outputs, "
    "experiment results, and data quality summaries. The objective is to "
    "support management decisions using available evidence."
)

# --------------------------------------------------
# 2. AI-ASSISTED FINDINGS
# --------------------------------------------------

add_section(
    "2. AI-Assisted Findings",
    "The analysis highlights differences between day and night operations, "
    "contribution margin performance, customer order behaviour, and the "
    "free delivery experiment. These findings should be interpreted using "
    "the actual values in the project output files."
)

add_csv_table(
    "Business Questions – Results",
    business_answers
)

add_csv_table(
    "Day and Night Contribution Margin",
    load_csv("contribution_margin_night_day.csv")
)

add_csv_table(
    "City Net GMV",
    load_csv("city_net_gmv.csv")
)

add_csv_table(
    "City and Hour Contribution Margin",
    load_csv("contribution_margin_city_hour.csv")
)

# --------------------------------------------------
# 3. EXPERIMENT EVALUATION
# --------------------------------------------------

add_section(
    "3. Experiment Evaluation",
    "The free delivery experiment compares control and treatment groups. "
    "Order lift and contribution margin must be considered together. "
    "An increase in orders does not automatically mean an increase in profit."
)

add_csv_table(
    "Experiment Summary",
    experiment_summary
)

add_csv_table(
    "Weekly Experiment Trend",
    weekly_trend
)

# --------------------------------------------------
# 4. DATA QUALITY
# --------------------------------------------------

add_section(
    "4. Data Quality Assessment",
    "Data quality affects the reliability of business conclusions. "
    "The following table contains the data quality findings produced "
    "by the project."
)

add_csv_table(
    "Data Quality Summary",
    data_quality
)

# --------------------------------------------------
# 5. FINDINGS REQUIRING VALIDATION
# --------------------------------------------------

add_section(
    "5. Findings Requiring Further Validation",
    "Before making major business decisions, management should validate "
    "whether the observed results remain consistent across different "
    "weeks, cities, customer groups, and operating conditions."
)

# --------------------------------------------------
# 6. EXPERIMENT LIMITATIONS
# --------------------------------------------------

add_section(
    "6. Experiment Limitations",
    "Experiment results should be interpreted with care. Check the "
    "assignment process, sample size, experiment duration, possible "
    "customer differences, and contribution margin impact before "
    "implementing the treatment across all customers."
)

add_csv_table(
    "Experiment Assignment Records",
    experiment_assignment
)

# --------------------------------------------------
# 7. CONCLUSIONS MANAGEMENT SHOULD AVOID
# --------------------------------------------------

add_section(
    "7. Conclusions Management Should Avoid",
    "Management should avoid assuming that higher order volume always "
    "means higher profitability. A result observed during the experiment "
    "should not automatically be treated as a permanent business outcome. "
    "Correlation alone does not establish causation."
)

# --------------------------------------------------
# 8. FINAL ANALYTICAL JUDGMENT
# --------------------------------------------------

add_section(
    "8. Final Analytical Judgment",
    "The available project outputs provide a basis for evaluating "
    "Zippto's day and night performance and the free delivery experiment. "
    "Management should prioritize profitable growth, validate data quality, "
    "and monitor contribution margin before making operational changes."
)

# --------------------------------------------------
# 9. SOURCE FILE AUDIT
# --------------------------------------------------

doc.add_heading("9. Source File Audit", level=1)

source_files = [
    "final_12_business_answers.csv",
    "data_quality_summary.csv",
    "experiment_summary.csv",
    "experiment_weekly_trend.csv",
    "experiment_assignment.csv",
    "cleaned_transactions.csv",
    "contribution_margin_night_day.csv",
    "contribution_margin_city_hour.csv",
    "city_net_gmv.csv"
]

for filename in source_files:
    status = "Available" if (OUTPUT_DIR / filename).exists() else "Missing"
    doc.add_paragraph(f"{filename}: {status}", style="List Bullet")

doc.add_paragraph(
    f"\nBusiness answer records loaded: {len(business_answers)}"
)
doc.add_paragraph(
    f"Data quality records loaded: {len(data_quality)}"
)
doc.add_paragraph(
    f"Experiment summary records loaded: {len(experiment_summary)}"
)
doc.add_paragraph(
    f"Weekly experiment records loaded: {len(weekly_trend)}"
)
doc.add_paragraph(
    f"Cleaned transaction records loaded: {len(cleaned_transactions)}"
)

# --------------------------------------------------
# SAVE REPORT
# --------------------------------------------------

doc.save(REPORT_PATH)

print("\n======================================")
print("M7 REPORT GENERATED SUCCESSFULLY")
print("======================================")
print(f"Saved at: {REPORT_PATH}")
print(f"Business answer records: {len(business_answers)}")
print(f"Data quality records: {len(data_quality)}")
print(f"Experiment records: {len(experiment_summary)}")
print(f"Weekly trend records: {len(weekly_trend)}")
print(f"Cleaned transaction records: {len(cleaned_transactions)}")
