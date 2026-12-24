
import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from pathlib import Path

# ==========================================
# 1. PAGE CONFIGURATION
# ==========================================

st.set_page_config(
    page_title="Zippto | Night Owl Analytics",
    page_icon="🌙",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ==========================================
# 2. PROFESSIONAL CSS DESIGN
# ==========================================

st.markdown("""
<style>
    .stApp {
        background-color: #F4F7FB;
    }

    [data-testid="stSidebar"] {
        background-color: #101B32;
    }

    [data-testid="stSidebar"] * {
        color: #FFFFFF !important;
    }

    .main-title {
        font-size: 32px;
        font-weight: 800;
        color: #14213D;
        margin-bottom: 0px;
    }

    .subtitle {
        color: #64748B;
        font-size: 14px;
        margin-bottom: 25px;
    }

    .section-title {
        font-size: 21px;
        font-weight: 700;
        color: #14213D;
        margin-top: 15px;
        margin-bottom: 12px;
    }

    div[data-testid="stMetric"] {
        background: white;
        border: 1px solid #E2E8F0;
        padding: 17px;
        border-radius: 12px;
        box-shadow: 0 2px 8px rgba(15,23,42,0.04);
    }

    div[data-testid="stMetricLabel"] {
        color: #64748B;
    }

    div[data-testid="stMetricValue"] {
        color: #14213D;
        font-weight: 750;
    }

    .insight {
        background: #FFFFFF;
        padding: 17px;
        border-left: 4px solid #2563EB;
        border-radius: 8px;
        margin-bottom: 12px;
        color: #334155;
    }

    .footer {
        text-align: center;
        color: #94A3B8;
        font-size: 12px;
        padding: 25px;
    }

    div.block-container {
        padding-top: 2rem;
        padding-bottom: 2rem;
    }
</style>
""", unsafe_allow_html=True)

# ==========================================
# 3. COLOUR AND CHART SETTINGS
# ==========================================

NAVY = "#14213D"
BLUE = "#2563EB"
TEAL = "#0D9488"
ORANGE = "#F59E0B"
RED = "#DC2626"
GREY = "#64748B"

def chart_style(fig, height=370):
    fig.update_layout(
        height=height,
        paper_bgcolor="white",
        plot_bgcolor="white",
        font=dict(family="Arial", color=NAVY),
        title_font=dict(size=17, color=NAVY),
        margin=dict(l=25, r=25, t=65, b=35),
        legend_title_text="",
        hovermode="x unified"
    )
    fig.update_xaxes(showgrid=False)
    fig.update_yaxes(gridcolor="#E9EEF5")
    return fig

# ==========================================
# 4. LOAD PROJECT DATA
# ==========================================

BASE = Path(__file__).resolve().parent
OUTPUT = BASE / "outputs"

def load_csv(filename):
    path = OUTPUT / filename
    if path.exists():
        return pd.read_csv(path)
    return None

weekly_data = load_csv("experiment_weekly_trend.csv")
city_file = load_csv("city_net_gmv.csv")
quality_data = load_csv("data_quality_summary.csv")
answer_data = load_csv("final_12_business_answers.csv")

# ==========================================
# 5. SIDEBAR
# ==========================================

with st.sidebar:
    st.markdown("## 🌙 ZIPPTО")
    st.caption("NIGHT OWL ANALYTICS")
    st.divider()

    page = st.radio(
        "NAVIGATION",
        [
            "Executive Overview",
            "City Performance",
            "Night vs Day",
            "Experiment Analysis",
            "Data Quality",
            "Business Recommendations"
        ]
    )

    st.divider()

    st.markdown("### Project Information")
    st.caption("Business Analytics Project")
    st.caption("Analysis period: 16 weeks")
    st.caption("Launch date: 28 September 2026")
    st.caption("Currency: Indian Rupees (₹)")

# ==========================================
# 6. HEADER
# ==========================================

st.markdown(
    '<div class="main-title">Zippto | Night Owl Analytics</div>',
    unsafe_allow_html=True
)

st.markdown(
    '<div class="subtitle">'
    'Executive Business Intelligence Dashboard '
    '| Performance, Profitability & Experiment Insights'
    '</div>',
    unsafe_allow_html=True
)

# ==========================================
# PAGE 1: EXECUTIVE OVERVIEW
# ==========================================

if page == "Executive Overview":

    st.markdown(
        '<div class="section-title">Business Performance Overview</div>',
        unsafe_allow_html=True
    )

    c1, c2, c3, c4 = st.columns(4)

    c1.metric("Delivered Orders", "316,981")
    c2.metric("Night Order Share", "16.89%")
    c3.metric("Night AOV", "₹475.08")
    c4.metric("Day AOV", "₹575.30")

    st.write("")

    c5, c6, c7, c8 = st.columns(4)

    c5.metric("Night On-time", "80.31%")
    c6.metric("Day On-time", "66.58%")
    c7.metric("Night Margin / Order", "₹-22.78")
    c8.metric("Day Margin / Order", "₹97.17")

    st.divider()

    st.markdown("### Business Performance Snapshot")

    city_df = pd.DataFrame({
        "City": ["Bengaluru", "Mumbai", "Gurugram", "Hyderabad"],
        "Net GMV": [
            32123771.74,
            29164027.49,
            17017372.66,
            16815852.52
        ]
    })

    col1, col2 = st.columns(2)

    with col1:
        fig = px.bar(
            city_df,
            x="City",
            y="Net GMV",
            title="Net GMV by City",
            text_auto=".3s",
            color="Net GMV",
            color_continuous_scale="Blues"
        )
        fig.update_layout(coloraxis_showscale=False)
        st.plotly_chart(chart_style(fig), use_container_width=True)

    with col2:
        performance = pd.DataFrame({
            "Period": ["Night", "Day"],
            "Margin": [-22.78, 97.17]
        })

        fig = px.bar(
            performance,
            x="Period",
            y="Margin",
            title="Contribution Margin per Order",
            color="Period",
            color_discrete_map={
                "Night": RED,
                "Day": TEAL
            },
            text_auto=".2f"
        )
        st.plotly_chart(chart_style(fig), use_container_width=True)

    st.markdown("### Executive Highlights")

    st.markdown("""
    <div class="insight">
    <b>Revenue:</b> Bengaluru records the highest net GMV among the four cities.
    </div>
    <div class="insight">
    <b>Profitability:</b> Night operations have negative contribution margin per order.
    </div>
    <div class="insight">
    <b>Delivery:</b> Night on-time performance is higher than day performance.
    </div>
    <div class="insight">
    <b>Customer behaviour:</b> Night AOV is lower than day AOV.
    </div>
    """, unsafe_allow_html=True)

# ==========================================
# PAGE 2: CITY PERFORMANCE
# ==========================================

elif page == "City Performance":

    st.markdown("## City-wise Business Performance")

    city_df = pd.DataFrame({
        "City": ["Bengaluru", "Mumbai", "Gurugram", "Hyderabad"],
        "Gross GMV": [
            32768928.70, 29750190.00,
            17351666.92, 17133019.82
        ],
        "Refunded GMV": [
            645156.96, 586162.51,
            334294.26, 317167.30
        ],
        "Net GMV": [
            32123771.74, 29164027.49,
            17017372.66, 16815852.52
        ]
    })

    selected_city = st.selectbox(
        "Select city",
        ["All Cities"] + city_df["City"].tolist()
    )

    display_df = city_df.copy()

    if selected_city != "All Cities":
        display_df = display_df[
            display_df["City"] == selected_city
        ]

    col1, col2 = st.columns(2)

    with col1:
        fig = px.bar(
            display_df,
            x="City",
            y="Net GMV",
            title="Net GMV Comparison",
            text_auto=".3s",
            color="Net GMV",
            color_continuous_scale="Blues"
        )
        fig.update_layout(coloraxis_showscale=False)
        st.plotly_chart(chart_style(fig), use_container_width=True)

    with col2:
        fig = px.bar(
            display_df,
            x="City",
            y="Refunded GMV",
            title="Refunded GMV by City",
            text_auto=".3s",
            color="Refunded GMV",
            color_continuous_scale="Reds"
        )
        fig.update_layout(coloraxis_showscale=False)
        st.plotly_chart(chart_style(fig), use_container_width=True)

    st.markdown("### City Financial Summary")
    st.dataframe(
        display_df.style.format({
            "Gross GMV": "₹{:,.2f}",
            "Refunded GMV": "₹{:,.2f}",
            "Net GMV": "₹{:,.2f}"
        }),
        use_container_width=True,
        hide_index=True
    )

# ==========================================
# PAGE 3: NIGHT VS DAY
# ==========================================

elif page == "Night vs Day":

    st.markdown("## Night vs Day Performance")

    comparison = pd.DataFrame({
        "Metric": [
            "Average Order Value",
            "On-time Delivery (%)",
            "Refund Rate (%)",
            "Contribution Margin"
        ],
        "Night": [475.08, 80.31, 2.72, -22.78],
        "Day": [575.30, 66.58, 1.81, 97.17]
    })

    col1, col2 = st.columns(2)

    with col1:
        fig = go.Figure()

        fig.add_trace(go.Bar(
            name="Night",
            x=["AOV", "On-time %", "Refund %"],
            y=[475.08, 80.31, 2.72],
            marker_color=BLUE
        ))

        fig.add_trace(go.Bar(
            name="Day",
            x=["AOV", "On-time %", "Refund %"],
            y=[575.30, 66.58, 1.81],
            marker_color=TEAL
        ))

        fig.update_layout(
            barmode="group",
            title="Night vs Day Comparison"
        )

        st.plotly_chart(chart_style(fig), use_container_width=True)

    with col2:
        margin = pd.DataFrame({
            "Period": ["Night", "Day"],
            "Contribution Margin": [-22.78, 97.17]
        })

        fig = px.bar(
            margin,
            x="Period",
            y="Contribution Margin",
            color="Period",
            color_discrete_map={
                "Night": RED,
                "Day": TEAL
            },
            title="Contribution Margin Comparison",
            text_auto=".2f"
        )

        st.plotly_chart(chart_style(fig), use_container_width=True)

    st.markdown("### Detailed Comparison")

    st.dataframe(
        comparison.style.format({
            "Night": "{:.2f}",
            "Day": "{:.2f}"
        }),
        use_container_width=True,
        hide_index=True
    )

    st.info(
        "Night operations achieve better on-time delivery, "
        "but have lower AOV, higher refund rate and negative "
        "contribution margin."
    )

# ==========================================
# PAGE 4: EXPERIMENT ANALYSIS
# ==========================================

elif page == "Experiment Analysis":

    st.markdown("## Free Delivery Experiment")

    c1, c2, c3 = st.columns(3)

    c1.metric("Control Orders / User", "0.6501")
    c2.metric("Free Delivery Orders / User", "0.7467")
    c3.metric("Order Lift", "+14.85%")

    st.divider()

    experiment = pd.DataFrame({
        "Group": ["Control", "Free Delivery"],
        "Night Orders": [13589, 15754],
        "AOV": [474.54, 475.54],
        "Variable Contribution": [61.99, 37.26]
    })

    col1, col2 = st.columns(2)

    with col1:
        fig = px.bar(
            experiment,
            x="Group",
            y="Night Orders",
            title="Night Orders by Experiment Group",
            color="Group",
            color_discrete_sequence=[BLUE, TEAL],
            text_auto=True
        )
        st.plotly_chart(chart_style(fig), use_container_width=True)

    with col2:
        fig = px.bar(
            experiment,
            x="Group",
            y="Variable Contribution",
            title="Average Variable Contribution per Order",
            color="Group",
            color_discrete_sequence=[BLUE, ORANGE],
            text_auto=".2f"
        )
        st.plotly_chart(chart_style(fig), use_container_width=True)

    st.markdown("### Weekly Experiment Trend")

    if weekly_data is not None:

        if all(
            col in weekly_data.columns
            for col in [
                "week", "experiment_group", "orders_per_user"
            ]
        ):

            fig = px.line(
                weekly_data,
                x="week",
                y="orders_per_user",
                color="experiment_group",
                markers=True,
                title="Weekly Night Orders per Assigned User",
                color_discrete_map={
                    "control": BLUE,
                    "free_delivery": TEAL
                }
            )

            st.plotly_chart(
                chart_style(fig, 430),
                use_container_width=True
            )

        else:
            st.warning(
                "Weekly file columns do not match the expected format."
            )

    else:
        st.warning("Weekly experiment file was not found.")

    st.markdown("### Experiment Interpretation")

    st.markdown("""
    <div class="insight">
    <b>Positive result:</b> Free delivery group recorded a 14.85%
    increase in night orders per assigned user.
    </div>
    <div class="insight">
    <b>Cost concern:</b> Average variable contribution was lower
    for the free delivery group (₹37.26 vs ₹61.99).
    </div>
    <div class="insight">
    <b>Trend:</b> The free delivery advantage became smaller in
    the later weeks. This is consistent with a possible novelty
    effect, but does not prove one.
    </div>
    """, unsafe_allow_html=True)

    st.caption(
        "95% confidence interval for the difference in night "
        "orders per assigned user: 0.06685 to 0.12636."
    )

# ==========================================
# PAGE 5: DATA QUALITY
# ==========================================

elif page == "Data Quality":

    st.markdown("## Data Quality & Validation")

    c1, c2, c3, c4 = st.columns(4)

    c1.metric("Raw Rows", "340,249")
    c2.metric("Duplicate Rows Removed", "3,702")
    c3.metric("UTC Timestamp Rows", "102,224")
    c4.metric("Test Orders Removed", "917")

    st.divider()

    quality = pd.DataFrame({
        "Quality Check": [
            "Duplicate rows removed",
            "UTC timestamp rows",
            "City variations standardized",
            "Refunded rows retained",
            "Test orders remaining"
        ],
        "Result": [
            "3,702",
            "102,224",
            "9 variations to 4 cities",
            "10,005",
            "0"
        ]
    })

    st.dataframe(
        quality,
        use_container_width=True,
        hide_index=True
    )

    if quality_data is not None:
        st.markdown("### Detailed Data Quality Report")
        st.dataframe(
            quality_data,
            use_container_width=True,
            hide_index=True
        )

    st.success(
        "No test orders remained in the cleaned dataset. "
        "Duplicate rows were removed during data cleaning."
    )

# ==========================================
# PAGE 6: RECOMMENDATIONS
# ==========================================

elif page == "Business Recommendations":

    st.markdown("## Management Recommendations")

    st.markdown("""
    ### 1. Improve night profitability

    Night contribution margin is negative at ₹-22.78 per order.
    Review store operating costs, delivery fees and order density.

    ### 2. Focus on Hyderabad

    Hyderabad records the most negative night contribution
    margin at ₹-53.96 per order. Investigate its night operating
    costs and order economics.

    ### 3. Evaluate free delivery carefully

    Free delivery increased night orders per assigned user
    by 14.85%, but reduced average variable contribution
    per order from ₹61.99 to ₹37.26.

    ### 4. Protect delivery performance

    Night on-time delivery is 80.31%, compared with 66.58%
    during the day. Study the operational practices that
    contribute to this difference.

    ### 5. Monitor refunds

    Night refund rate is 2.72%, compared with 1.81% during
    the day. Investigate the causes of night refunds.
    """)

    st.warning(
        "Management decision: Do not expand free delivery "
        "across all night customers without evaluating its "
        "impact on total contribution and long-term customer behaviour."
    )

# ==========================================
# 7. DOWNLOAD FINAL ANSWERS
# ==========================================

st.divider()

with st.expander("View and download the 12 business answers"):

    if answer_data is not None:
        st.dataframe(
            answer_data,
            use_container_width=True,
            hide_index=True
        )

        st.download_button(
            "Download final business answers",
            answer_data.to_csv(index=False).encode("utf-8"),
            file_name="final_12_business_answers.csv",
            mime="text/csv"
        )
    else:
        st.warning("Final answers CSV was not found.")

# ==========================================
# 8. FOOTER
# ==========================================

st.markdown("""
<div class="footer">
    ZIPPTO NIGHT OWL | BUSINESS ANALYTICS PROJECT<br>
    Executive Analytics Dashboard | Prepared using Python, Streamlit & Plotly
</div>
""", unsafe_allow_html=True)
