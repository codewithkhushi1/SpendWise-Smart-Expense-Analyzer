
import pandas as pd


# Expense categories and related keywords
CATEGORIES = {
    "Food": [
        "zomato", "swiggy", "restaurant",
        "food", "cafe", "pizza", "grocery"
    ],
    "Shopping": [
        "amazon", "flipkart", "myntra",
        "shopping", "clothes"
    ],
    "Travel": [
        "uber", "ola", "fuel", "train",
        "metro", "bus", "petrol"
    ],
    "Bills": [
        "electricity", "internet",
        "recharge", "water bill"
    ],
    "Entertainment": [
        "netflix", "spotify", "movie",
        "cinema", "gaming"
    ],
    "Housing": [
        "rent", "hostel", "maintenance"
    ],
    "Healthcare": [
        "medicine", "hospital",
        "doctor", "pharmacy"
    ],
    "Education": [
        "course", "college", "books",
        "tuition", "udemy"
    ]
}


# Function 1: Automatically categorize expenses
def categorize_expense(description):

    description = str(description).lower()

    for category, keywords in CATEGORIES.items():

        for keyword in keywords:

            if keyword in description:
                return category

    return "Other"


# Function 2: Clean the uploaded dataset
def clean_data(df):

    df = df.copy()

    df.columns = df.columns.str.strip()

    required_columns = [
        "Date", "Description", "Amount"
    ]

    if not all(
        col in df.columns for col in required_columns
    ):
        raise ValueError(
            "CSV must contain Date, Description and Amount."
        )

    df = df[required_columns].copy()

    df["Date"] = pd.to_datetime(
        df["Date"],
        format="%Y-%m-%d",
        errors="coerce"
    )

    df["Amount"] = pd.to_numeric(
        df["Amount"],
        errors="coerce"
    )

    df["Description"] = (
        df["Description"].astype("string").str.strip()
    )

    df = df.dropna(
        subset=["Date", "Description", "Amount"]
    )

    df = df[
        (df["Amount"] > 0)
        & (df["Amount"] < float("inf"))
        & (df["Description"] != "")
    ].copy()

    df["Category"] = df["Description"].apply(
        categorize_expense
    )

    df["Month"] = df["Date"].dt.to_period("M").astype(str)

    df = df.sort_values("Date")

    return df.reset_index(drop=True)


# Function 3: Calculate dashboard metrics
def calculate_metrics(df, budget):

    total_expenses = df["Amount"].sum()

    remaining_budget = budget - total_expenses

    budget_used = (total_expenses / budget) * 100

    average_expense = (
        df["Amount"].mean() if not df.empty else 0
    )

    return {
        "total_expenses": total_expenses,
        "remaining_budget": remaining_budget,
        "budget_used": budget_used,
        "average_expense": average_expense,
        "transactions": len(df)
    }


# Function 4: Category-wise analysis
def category_summary(df):

    summary = df.groupby(
        "Category", as_index=False
    )["Amount"].sum()

    return summary.sort_values(
        "Amount", ascending=False
    )


# Function 5: Generate spending insights
def generate_insights(df, budget):

    insights = []

    if df.empty:
        return ["No expense data available."]

    total = df["Amount"].sum()

    summary = category_summary(df)

    highest = summary.iloc[0]

    percentage = highest["Amount"] / total * 100

    insights.append(
        f"{highest['Category']} is your highest spending "
        f"category, representing {percentage:.1f}% "
        f"of your total expenses."
    )

    if total > budget:

        insights.append(
            f"You exceeded your budget by "
            f"Rs. {total - budget:,.2f}."
        )

    elif total >= budget * 0.8:

        insights.append(
            "You have used at least 80% of your budget."
        )

    else:

        insights.append(
            f"You have Rs. {budget - total:,.2f} "
            f"remaining in your budget."
        )

    highest_transaction = df.loc[
        df["Amount"].idxmax()
    ]

    insights.append(
        f"Your largest transaction was "
        f"{highest_transaction['Description']} "
        f"for Rs. {highest_transaction['Amount']:,.2f}."
    )

    return insights
