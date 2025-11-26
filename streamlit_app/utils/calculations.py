from datetime import datetime

import pandas as pd


def format_amount(amount_paisa, currency="Rs"):
    """Formats an amount from paisa (integer) to a display string (e.g., "Rs 12.50")."""
    return f"{currency} {amount_paisa / 100:.2f}"


def get_total_income(transactions, month=None, year=None):
    """Calculates total income for a given month/year or overall."""
    total_income = 0
    for t in transactions:
        if t["type"] == "income":
            tx_date = datetime.strptime(t["date"], "%Y-%m-%d")
            if (month is None or tx_date.month == month) and (
                year is None or tx_date.year == year
            ):
                total_income += t["amount"]
    return total_income


def get_total_expenses(transactions, month=None, year=None):
    """Calculates total expenses for a given month/year or overall."""
    total_expenses = 0
    for t in transactions:
        if t["type"] == "expense":
            tx_date = datetime.strptime(t["date"], "%Y-%m-%d")
            if (month is None or tx_date.month == month) and (
                year is None or tx_date.year == year
            ):
                total_expenses += t["amount"]
    return total_expenses


def get_balance(transactions, month=None, year=None):
    """Calculates the balance (income - expenses) for a given month/year or overall."""
    return get_total_income(transactions, month, year) - get_total_expenses(
        transactions, month, year
    )


def calculate_monthly_spending(transactions):
    """Calculates monthly spending for each category."""
    df = pd.DataFrame(transactions)
    if df.empty:
        return {}

    df["date"] = pd.to_datetime(df["date"])
    df["month_year"] = df["date"].dt.to_period("M")

    monthly_spending = {}
    for (month_year, category), group in df[df["type"] == "expense"].groupby(
        ["month_year", "category"]
    ):
        if month_year not in monthly_spending:
            monthly_spending[month_year] = {}
        monthly_spending[month_year][category] = group["amount"].sum()
    return monthly_spending


def calculate_category_spending(transactions, month=None, year=None):
    """Calculates spending per category for a given month/year."""
    category_spending = {}
    for t in transactions:
        if t["type"] == "expense":
            tx_date = datetime.strptime(t["date"], "%Y-%m-%d")
            if month is None or (tx_date.month == month and tx_date.year == year):
                category = t["category"]
                category_spending[category] = (
                    category_spending.get(category, 0) + t["amount"]
                )
    return category_spending


def get_budget_utilization(budget_amount, spent_amount):
    """Calculates budget utilization percentage."""
    if budget_amount == 0:
        return 100 if spent_amount > 0 else 0
    return (spent_amount / budget_amount) * 100


def get_monthly_transactions(transactions, month, year):
    """Filters transactions for a specific month and year."""
    return [
        t
        for t in transactions
        if datetime.strptime(t["date"], "%Y-%m-%d").month == month
        and datetime.strptime(t["date"], "%Y-%m-%d").year == year
    ]


def get_transactions_by_date_range(transactions, start_date, end_date):
    """Filters transactions by a date range."""
    filtered_transactions = []
    for t in transactions:
        tx_date = datetime.strptime(t["date"], "%Y-%m-%d").date()
        if start_date <= tx_date <= end_date:
            filtered_transactions.append(t)
    return filtered_transactions


def calculate_financial_health_score(transactions, budgets):
    """Calculates a financial health score."""
    if not transactions:
        return 0, ["No transactions to analyze."]

    current_month = datetime.now().month
    current_year = datetime.now().year

    monthly_income = get_total_income(transactions, current_month, current_year)
    monthly_expenses = get_total_expenses(transactions, current_month, current_year)

    score = 100
    recommendations = []

    # Savings Rate
    if monthly_income > 0:
        savings_rate = ((monthly_income - monthly_expenses) / monthly_income) * 100
        if savings_rate < 10:
            score -= 20
            recommendations.append("Savings rate is below 10%. Try to save more.")
        elif savings_rate >= 20:
            score += 10  # Bonus
    else:
        savings_rate = 0
        score -= 20
        recommendations.append(
            "No income recorded for this month. Track your income to improve your score."
        )

    # Budget Adherence
    if budgets:
        category_spending = calculate_category_spending(
            transactions, current_month, current_year
        )
        overspent_categories = 0
        for category, budget_amount in budgets.items():
            if category_spending.get(category, 0) > budget_amount:
                overspent_categories += 1

        if overspent_categories > 0:
            score -= overspent_categories * 10
            recommendations.append(
                f"You are over budget in {overspent_categories} categories."
            )
    else:
        score -= 10
        recommendations.append(
            "No budgets set. Set budgets to improve financial tracking."
        )

    return max(0, min(100, score)), recommendations
