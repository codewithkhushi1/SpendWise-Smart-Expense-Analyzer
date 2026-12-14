
import streamlit as st
import pandas as pd
import plotly.express as px

from pathlib import Path

from analyzer import (
    clean_data,
    calculate_metrics,
    category_summary,
    generate_insights
)


# =====================================
# 1. PAGE CONFIGURATION
# =====================================

st.set_page_config(
    page_title="SpendWise",
    page_icon="💰",
    layout="wide"
)

st.title("💰 SpendWise")

st.caption(
    "Smart Expense Analyzer | Personal Finance Analytics"
)

st.divider()


# =====================================
# 2. SIDEBAR
# =====================================

st.sidebar.title("SpendWise")

st.sidebar.caption("Your smart expense companion")

st.sidebar.header("Dashboard Settings")

budget = st.sidebar.number_input(
    "Monthly Budget (₹)",
    min_value=100,
    value=30000,
    step=500
)

uploaded_file = st.sidebar.file_uploader(
    "Upload Expense CSV",
    type=["csv"]
)

st.sidebar.caption(
    "Required columns: Date, Description, Amount"
)

st.sidebar.caption(
    "Date format: YYYY-MM-DD"
)


# =====================================
# 3. LOAD THE DATASET
# =====================================

BASE_DIR = Path(__file__).resolve().parent

DATA_PATH = BASE_DIR / "data" / "expenses.csv"

try:

    if uploaded_file is not None:

        raw_data = pd.read_csv(uploaded_file)

        st.sidebar.success("CSV uploaded successfully")

    else:

        raw_data = pd.read_csv(DATA_PATH)

        st.sidebar.info("Using sample expense data")

    df = clean_data(raw_data)

    removed_rows = len(raw_data) - len(df)

    if removed_rows > 0:

        st.warning(
            f"{removed_rows} invalid records were removed."
        )

except Exception as error:

    st.error(f"Unable to load data: {error}")

    st.stop()


if df.empty:

    st.warning("No valid expense records found.")

    st.stop()


# =====================================
# 4. MONTH FILTER
# =====================================

months = sorted(
    df["Month"].unique(),
    reverse=True
)

selected_month = st.sidebar.selectbox(
    "Select Month",
    months
)

monthly_data = df[
    df["Month"] == selected_month
].copy()

st.subheader(f"Financial Overview - {selected_month}")


# =====================================
# 5. CALCULATE KEY METRICS
# =====================================

metrics = calculate_metrics(
    monthly_data,
    budget
)

col1, col2, col3, col4 = st.columns(4)

col1.metric(
    "Monthly Budget",
    f"₹{budget:,.0f}"
)

col2.metric(
    "Total Expenses",
    f"₹{metrics['total_expenses']:,.0f}"
)

col3.metric(
    "Remaining Budget",
    f"₹{metrics['remaining_budget']:,.0f}"
)

col4.metric(
    "Budget Utilized",
    f"{metrics['budget_used']:.1f}%"
)


# =====================================
# 6. BUDGET PROGRESS BAR
# =====================================

st.write("Monthly Budget Progress")

progress = min(
    metrics["budget_used"] / 100,
    1.0
)

st.progress(float(progress))

if metrics["total_expenses"] > budget:

    st.error("You have exceeded your monthly budget!")

elif metrics["budget_used"] >= 80:

    st.warning("You are approaching your budget limit.")

else:

    st.success("Your expenses are within your budget.")

st.divider()


# =====================================
# 7. CATEGORY ANALYSIS
# =====================================

categories = category_summary(monthly_data)

left, right = st.columns(2)

with left:

    st.subheader("Expense Distribution")

    pie_chart = px.pie(
        categories,
        names="Category",
        values="Amount",
        hole=0.5,
        color_discrete_sequence=px.colors.qualitative.Set2
    )

    pie_chart.update_traces(
        textposition="inside",
        textinfo="percent+label"
    )

    st.plotly_chart(
        pie_chart,
        use_container_width=True
    )


with right:

    st.subheader("Category Comparison")

    bar_chart = px.bar(
        categories,
        x="Category",
        y="Amount",
        color="Category",
        text_auto=True,
        color_discrete_sequence=px.colors.qualitative.Set2
    )

    bar_chart.update_layout(
        showlegend=False,
        yaxis_title="Amount (₹)",
        xaxis_title="Expense Category"
    )

    st.plotly_chart(
        bar_chart,
        use_container_width=True
    )


# =====================================
# 8. DAILY SPENDING TREND
# =====================================

st.subheader("Daily Spending Trend")

daily_data = monthly_data.groupby(
    "Date",
    as_index=False
)["Amount"].sum()

daily_chart = px.line(
    daily_data,
    x="Date",
    y="Amount",
    markers=True
)

daily_chart.update_traces(
    line_color="#00C9A7",
    line_width=3
)

daily_chart.update_layout(
    xaxis_title="Date",
    yaxis_title="Expenses (₹)"
)

st.plotly_chart(
    daily_chart,
    use_container_width=True
)


# =====================================
# 9. MONTHLY SPENDING TREND
# =====================================

st.subheader("Monthly Spending Comparison")

monthly_trend = df.groupby(
    "Month",
    as_index=False
)["Amount"].sum()

monthly_chart = px.bar(
    monthly_trend,
    x="Month",
    y="Amount",
    text_auto=True,
    color_discrete_sequence=["#00C9A7"]
)

monthly_chart.update_layout(
    xaxis_title="Month",
    yaxis_title="Total Expenses (₹)"
)

st.plotly_chart(
    monthly_chart,
    use_container_width=True
)

st.divider()


# =====================================
# 10. SMART SPENDING INSIGHTS
# =====================================

st.subheader("💡 Smart Spending Insights")

insights = generate_insights(
    monthly_data,
    budget
)

for insight in insights:

    st.info(insight)


c1, c2 = st.columns(2)

c1.metric(
    "Total Transactions",
    metrics["transactions"]
)

c2.metric(
    "Average Transaction",
    f"₹{metrics['average_expense']:,.2f}"
)

st.divider()


# =====================================
# 11. TRANSACTION HISTORY
# =====================================

st.subheader("Transaction History")

available_categories = sorted(
    monthly_data["Category"].unique()
)

selected_categories = st.multiselect(
    "Filter by Category",
    available_categories,
    default=available_categories
)

filtered_data = monthly_data[
    monthly_data["Category"].isin(selected_categories)
].copy()

display_data = filtered_data.drop(
    columns=["Month"]
).copy()

display_data["Date"] = (
    display_data["Date"].dt.strftime("%Y-%m-%d")
)

st.dataframe(
    display_data,
    use_container_width=True,
    hide_index=True
)

st.caption(
    f"Showing {len(display_data)} transactions. "
    "Dashboard totals represent the entire selected month."
)


# =====================================
# 12. DOWNLOAD EXPENSE REPORT
# =====================================

csv_report = display_data.to_csv(
    index=False
).encode("utf-8")

st.download_button(
    label="📥 Download Expense Report",
    data=csv_report,
    file_name=f"SpendWise_{selected_month}.csv",
    mime="text/csv"
)


# =====================================
# 13. FOOTER
# =====================================

st.divider()

st.caption(
    "SpendWise | Built with Python, Pandas, "
    "Plotly and Streamlit"
)

st.sidebar.divider()

st.sidebar.caption(
    "Data Science & Analytics Mini Project"
)

