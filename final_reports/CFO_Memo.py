
import csv
from pathlib import Path
from datetime import datetime

from docx import Document
from docx.shared import Inches, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_CELL_VERTICAL_ALIGNMENT


# --------------------------------------------------
# 1. PROJECT PATHS
# --------------------------------------------------

PROJECT_DIR = Path(__file__).resolve().parent.parent
OUTPUT_DIR = PROJECT_DIR / "outputs"
REPORT_DIR = Path(__file__).resolve().parent

REPORT_DIR.mkdir(parents=True, exist_ok=True)

REPORT_PATH = REPORT_DIR / "M6_CFO_Recommendation_Memo.docx"


# --------------------------------------------------
# 2. READ EXISTING CSV FILES
# --------------------------------------------------

def read_csv(filename):
    possible_paths = [
        OUTPUT_DIR / filename,
        PROJECT_DIR / filename
    ]

    for path in possible_paths:
        if path.exists():
            with open(path, "r", encoding="utf-8-sig", newline="") as file:
                return list(csv.DictReader(file))

    print("File not found:", filename)
    return []


business_answers = read_csv("final_12_business_answers.csv")
city_results = read_csv("city_net_gmv.csv")
night_day_results = read_csv("contribution_margin_night_day.csv")
experiment_results = read_csv("experiment_summary.csv")
weekly_results = read_csv("experiment_weekly_trend.csv")


# --------------------------------------------------
# 3. CREATE WORD DOCUMENT
# --------------------------------------------------

doc = Document()

section = doc.sections[0]
section.top_margin = Inches(0.7)
section.bottom_margin = Inches(0.7)
section.left_margin = Inches(0.8)
section.right_margin = Inches(0.8)

styles = doc.styles

styles["Normal"].font.name = "Aptos"
styles["Normal"].font.size = Pt(10)

styles["Title"].font.name = "Aptos Display"
styles["Title"].font.size = Pt(27)
styles["Title"].font.bold = True
styles["Title"].font.color.rgb = RGBColor(31, 78, 121)

for style_name in ["Heading 1", "Heading 2"]:
    styles[style_name].font.name = "Aptos"
    styles[style_name].font.color.rgb = RGBColor(31, 78, 121)


# --------------------------------------------------
# 4. HELPER FUNCTIONS
# --------------------------------------------------

def add_paragraph(text):
    doc.add_paragraph(text)


def add_bullet(text):
    doc.add_paragraph(text, style="List Bullet")


def add_table(headers, rows):
    table = doc.add_table(rows=1, cols=len(headers))
    table.style = "Light Shading Accent 1"
    table.alignment = WD_TABLE_ALIGNMENT.CENTER

    for i, header in enumerate(headers):
        cell = table.rows[0].cells[i]
        cell.text = str(header)
        for run in cell.paragraphs[0].runs:
            run.bold = True
            run.font.color.rgb = RGBColor(255, 255, 255)

    for row in rows:
        cells = table.add_row().cells

        for i, value in enumerate(row):
            cells[i].text = str(value)
            cells[i].vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER

    doc.add_paragraph()


def add_csv_section(title, filename, data):
    doc.add_heading(title, level=2)

    if not data:
        add_paragraph(
            f"No data was loaded from {filename}. "
            "Please verify the source CSV file."
        )
        return

    headers = list(data[0].keys())

    rows = [
        [row.get(header, "") for header in headers]
        for row in data[:30]
    ]

    add_table(headers, rows)

    if len(data) > 30:
        add_paragraph(
            f"Showing the first 30 of {len(data)} records. "
            f"See {filename} for the complete dataset."
        )


# --------------------------------------------------
# 5. COVER PAGE
# --------------------------------------------------

title = doc.add_paragraph()
title.alignment = WD_ALIGN_PARAGRAPH.CENTER

run = title.add_run("ZIPTTO")
run.bold = True
run.font.size = Pt(18)
run.font.color.rgb = RGBColor(31, 78, 121)

subtitle = doc.add_paragraph()
subtitle.alignment = WD_ALIGN_PARAGRAPH.CENTER

run = subtitle.add_run("NIGHT OWL BUSINESS ANALYTICS")
run.bold = True
run.font.size = Pt(13)

doc.add_paragraph("\n")

heading = doc.add_paragraph()
heading.alignment = WD_ALIGN_PARAGRAPH.CENTER

run = heading.add_run("CFO RECOMMENDATION MEMO")
run.bold = True
run.font.size = Pt(25)
run.font.color.rgb = RGBColor(31, 78, 121)

doc.add_paragraph("\n")

info = [
    "Prepared for: Chief Financial Officer",
    "Project: Zippto Night Owl Analytics",
    "Analysis period: 16 weeks",
    "Report type: Business and Financial Recommendations",
    "Prepared on: " + datetime.now().strftime("%d %B %Y"),
    "Data basis: Existing project analysis outputs"
]

for item in info:
    p = doc.add_paragraph(item)
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER

doc.add_paragraph("\n")
p = doc.add_paragraph(
    "CONFIDENTIAL – INTERNAL BUSINESS ANALYSIS"
)
p.alignment = WD_ALIGN_PARAGRAPH.CENTER

doc.add_page_break()


# --------------------------------------------------
# 6. EXECUTIVE SUMMARY
# --------------------------------------------------

doc.add_heading("1. Executive Summary", level=1)

add_paragraph(
    "This memo presents the financial and operational findings "
    "from Zippto's 16-week Night Owl business analysis."
)

add_paragraph(
    "The analysis covered delivered orders, city-level GMV, "
    "night versus day profitability, refunds, and the free "
    "delivery experiment."
)

add_paragraph(
    "The project recorded 316,981 cleaned delivered orders. "
    "Night orders represented 16.89% of delivered orders."
)

add_paragraph(
    "Night operations generated a negative contribution margin "
    "of ₹22.78 per order, compared with a positive ₹97.17 per "
    "order during the day."
)

add_paragraph(
    "The free delivery experiment increased night orders per "
    "assigned user by 14.85%. However, contribution per order "
    "decreased from ₹61.99 to ₹37.26."
)

add_paragraph(
    "The key financial implication is that order growth alone "
    "does not establish profitability. Management should "
    "evaluate incremental contribution and operating costs "
    "before expanding night-time promotions."
)


# --------------------------------------------------
# 7. OVERALL BUSINESS PERFORMANCE
# --------------------------------------------------

doc.add_heading("2. Overall Business Performance", level=1)

add_paragraph(
    "The analysis evaluated business performance across the "
    "available 16-week period."
)

add_bullet("Cleaned delivered orders: 316,981.")
add_bullet("Night order share: 16.89%.")
add_bullet(
    "City-wise net GMV was calculated as delivered GMV "
    "minus linked refunded GMV."
)

add_csv_section(
    "2.1 City-wise Net GMV",
    "city_net_gmv.csv",
    city_results
)

add_csv_section(
    "2.2 Business Question Results",
    "final_12_business_answers.csv",
    business_answers
)


# --------------------------------------------------
# 8. NIGHT VS DAY PERFORMANCE
# --------------------------------------------------

doc.add_heading("3. Night vs Day Financial Performance", level=1)

add_paragraph(
    "The comparison shows a significant difference between "
    "day and night contribution."
)

add_table(
    ["Metric", "Night", "Day"],
    [
        ["Average Order Value", "₹475.08", "₹575.30"],
        ["Contribution per Order", "-₹22.78", "₹97.17"],
        ["Refund Rate", "2.72%", "1.81%"]
    ]
)

add_paragraph(
    "Night operations have negative contribution per order, "
    "while daytime operations have positive contribution. "
    "This indicates that the current night operating model "
    "requires financial improvement."
)

add_csv_section(
    "3.1 Detailed Night and Day Contribution",
    "contribution_margin_night_day.csv",
    night_day_results
)


# --------------------------------------------------
# 9. FREE DELIVERY EXPERIMENT
# --------------------------------------------------

doc.add_heading("4. Free Delivery Experiment Analysis", level=1)

add_paragraph(
    "The experiment evaluated the effect of free delivery "
    "on night ordering behaviour and contribution."
)

add_table(
    ["Metric", "Control", "Free Delivery"],
    [
        ["Orders per assigned user", "0.6501", "0.7467"],
        ["Average Order Value", "₹474.54", "₹475.54"],
        ["Contribution per Order", "₹61.99", "₹37.26"]
    ]
)

add_paragraph(
    "The reported lift in night orders per assigned user "
    "was 14.85%. At the same time, contribution per order "
    "decreased by ₹24.73."
)

add_paragraph(
    "Therefore, the experiment indicates improved order "
    "activity but weaker contribution per order. The "
    "financial impact must be evaluated before scaling "
    "the promotion."
)

add_csv_section(
    "4.1 Experiment Summary",
    "experiment_summary.csv",
    experiment_results
)

add_csv_section(
    "4.2 Weekly Experiment Trend",
    "experiment_weekly_trend.csv",
    weekly_results
)


# --------------------------------------------------
# 10. BUSINESS RISKS
# --------------------------------------------------

doc.add_heading("5. Key Business Risks", level=1)

risks = [
    (
        "Night-time profitability",
        "Negative contribution per night order may create "
        "financial losses if the operating model continues unchanged."
    ),
    (
        "Refund exposure",
        "The observed night refund rate is higher than the "
        "day refund rate."
    ),
    (
        "Promotion economics",
        "Free delivery increases ordering activity but "
        "reduces contribution per order in the reported experiment."
    ),
    (
        "City-level differences",
        "Different city-level contribution results require "
        "location-specific operational investigation."
    ),
    (
        "Data quality",
        "The analysis identified duplicate order rows and raw "
        "UTC timestamp records. Their handling must remain "
        "documented and traceable."
    )
]

for risk, explanation in risks:
    p = doc.add_paragraph()
    p.add_run(risk + ": ").bold = True
    p.add_run(explanation)


# --------------------------------------------------
# 11. CFO RECOMMENDATIONS
# --------------------------------------------------

doc.add_heading("6. Financial Recommendations", level=1)

recommendations = [
    (
        "Improve night contribution",
        "Review rider costs, packaging costs, night store costs, "
        "and order economics to identify the main sources of "
        "negative contribution."
    ),
    (
        "Investigate city-level losses",
        "Prioritise investigation of Hyderabad, which recorded "
        "the most negative night contribution margin per order "
        "at ₹53.96 below zero."
    ),
    (
        "Control free delivery spending",
        "Do not expand free delivery solely on the basis of "
        "order growth. Test targeted offers and monitor "
        "incremental contribution."
    ),
    (
        "Reduce refunds",
        "Investigate the reasons for night refunds and improve "
        "fulfilment, order accuracy, and service quality."
    ),
    (
        "Monitor financial KPIs",
        "Track contribution per order, refund rate, net GMV, "
        "and operating costs by city and time period."
    ),
    (
        "Use controlled expansion",
        "Evaluate improvements through further controlled "
        "experiments before scaling the night business."
    )
]

for title_text, explanation in recommendations:
    p = doc.add_paragraph(style="List Number")
    p.add_run(title_text + ": ").bold = True
    p.add_run(explanation)


# --------------------------------------------------
# 12. FINAL CFO DECISION
# --------------------------------------------------

doc.add_heading("7. Proposed CFO Decision", level=1)

add_paragraph(
    "Based on the available analysis, the recommended "
    "management approach is to improve night-time unit "
    "economics before pursuing aggressive expansion."
)

add_paragraph(
    "Free delivery should not be scaled across all night "
    "customers until its incremental financial impact "
    "has been validated."
)

add_paragraph(
    "Management should prioritise cost investigation, "
    "refund reduction, city-level profitability reviews, "
    "and further controlled testing."
)

add_paragraph(
    "These recommendations are based on the available "
    "16-week analysis and should be reviewed as additional "
    "operational and financial data becomes available."
)


# --------------------------------------------------
# 13. FOOTER
# --------------------------------------------------

for sec in doc.sections:
    footer = sec.footer.paragraphs[0]
    footer.alignment = WD_ALIGN_PARAGRAPH.CENTER
    footer.add_run(
        "ZIPTTO | NIGHT OWL BUSINESS ANALYTICS | CFO MEMO"
    ).font.size = Pt(8)


# --------------------------------------------------
# 14. SAVE REPORT
# --------------------------------------------------

doc.save(REPORT_PATH)

print("\n====================================")
print("M6 CFO REPORT GENERATED SUCCESSFULLY")
print("====================================")
print("Saved at:", REPORT_PATH)
print("Business answer records:", len(business_answers))
print("City records:", len(city_results))
print("Night/day records:", len(night_day_results))
print("Experiment records:", len(experiment_results))
print("Weekly experiment records:", len(weekly_results))
print("====================================")
