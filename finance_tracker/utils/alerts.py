from datetime import datetime, timedelta
from finance_tracker.utils import data_manager, calculations

def get_budget_alerts(transactions, budgets):
    """
    Generates alerts for categories approaching or exceeding their budget.
    """
    alerts = []
    current_month = datetime.now().month
    current_year = datetime.now().year

    # Get current month's spending per category
    monthly_transactions = calculations.get_monthly_transactions(transactions, current_month, current_year)
    current_month_spending = calculations.calculate_category_spending(monthly_transactions, current_month, current_year)

    for budget_key, budget_paisa in budgets.items():
        year, month, category = budget_key.split('-')
        if int(year) == current_year and int(month) == current_month:
            spent_paisa = current_month_spending.get(category, 0)
            utilization_percent = calculations.get_budget_utilization(budget_paisa, spent_paisa)

            if utilization_percent >= 100:
                alerts.append(f"🚨 Over Budget: You have exceeded your {category} budget by {calculations.format_amount(spent_paisa - budget_paisa)}!")
            elif utilization_percent >= 80:
                alerts.append(f"⚠️ Budget Warning: You are close to exceeding your {category} budget ({utilization_percent:.0f}% used).")
    return alerts

def get_large_transaction_alerts(transactions, income_threshold_percent=20):
    """
    Identifies large transactions relative to monthly income.
    """
    alerts = []
    current_month = datetime.now().month
    current_year = datetime.now().year

    monthly_income = calculations.get_total_income(transactions, current_month, current_year)
    
    if monthly_income == 0:
        return [] # Cannot determine large transactions without income

    large_transaction_threshold = (monthly_income * income_threshold_percent) / 100

    for t in transactions:
        if t['type'] == 'expense':
            tx_date = datetime.strptime(t['date'], '%Y-%m-%d')
            if tx_date.month == current_month and tx_date.year == current_year:
                if t['amount'] >= large_transaction_threshold:
                    alerts.append(
                        f"💸 Large Expense: A transaction of {calculations.format_amount(t['amount'])} for {t['category']} "
                        f"({t['description'] if t['description'] else 'No description'}) on {t['date']} "
                        f"is {income_threshold_percent}% or more of your monthly income."
                    )
    return alerts

def get_recommendations(transactions, budgets):
    """
    Provides smart financial recommendations based on spending patterns and budget adherence.
    """
    recommendations = []
    current_month = datetime.now().month
    current_year = datetime.now().year

    # Check for unbudgeted categories with significant spending
    all_expense_categories = set(data_manager.get_transaction_categories(type="expense"))
    active_budgets = {key.split('-')[2] for key in budgets.keys() if key.startswith(f"{current_year}-{current_month:02d}")}
    
    unbudgeted_categories_with_spending = []
    monthly_transactions = calculations.get_monthly_transactions(transactions, current_month, current_year)
    current_month_spending = calculations.calculate_category_spending(monthly_transactions, current_month, current_year)

    for category in all_expense_categories:
        if category not in active_budgets and current_month_spending.get(category, 0) > 0:
            unbudgeted_categories_with_spending.append((category, current_month_spending.get(category, 0)))
    
    if unbudgeted_categories_with_spending:
        for category, spent in unbudgeted_categories_with_spending:
            recommendations.append(f"💡 Recommendation: You spent {calculations.format_amount(spent)} on {category} this month. Consider setting a budget for this category.")

    # Identify overspending categories for reduction
    for budget_key, budget_paisa in budgets.items():
        year, month, category = budget_key.split('-')
        if int(year) == current_year and int(month) == current_month:
            spent_paisa = current_month_spending.get(category, 0)
            utilization_percent = calculations.get_budget_utilization(budget_paisa, spent_paisa)
            if utilization_percent > 100:
                recommendations.append(
                    f"📈 Overspending Alert: You consistently overspend in {category}. "
                    f"Try to reduce spending by {calculations.format_amount(spent_paisa - budget_paisa)}."
                )
            elif utilization_percent > 90 and spent_paisa > 0: # Nudge to reduce if close to budget
                 recommendations.append(
                    f"✨ Wise Spending: You're doing great with your {category} budget, but you're close to the limit. "
                    "Small reductions can make a big difference!"
                )
    
    # General savings tips (simple examples)
    total_income = calculations.get_total_income(transactions, current_month, current_year)
    total_expenses = calculations.get_total_expenses(transactions, current_month, current_year)
    net_saving = total_income - total_expenses
    if total_income > 0 and (net_saving / total_income) < 0.10: # If saving less than 10%
        recommendations.append("💰 Savings Tip: Your current savings rate is low. Try to follow the 50/30/20 rule (50% needs, 30% wants, 20% savings).")
    
    if not transactions:
        recommendations.append("🚀 Get Started: Log your income and expenses to unlock personalized insights and recommendations!")

    return recommendations

def get_daily_financial_check(transactions, budgets):
    """
    Provides a quick daily financial summary.
    """
    check_info = {}
    today = datetime.now().date()
    current_month = today.month
    current_year = today.year
    days_in_month = (datetime(current_year, current_month % 12 + 1, 1) - timedelta(days=1)).day
    days_passed = today.day

    all_transactions = calculations.get_monthly_transactions(transactions, current_month, current_year)
    
    today_spending = sum(
        t['amount'] for t in all_transactions 
        if t['type'] == 'expense' and datetime.strptime(t['date'], '%Y-%m-%d').date() == today
    )
    
    total_monthly_budget = 0
    for budget_key, budget_paisa in budgets.items():
        year, month, category = budget_key.split('-')
        if int(year) == current_year and int(month) == current_month:
            total_monthly_budget += budget_paisa

    estimated_daily_budget = total_monthly_budget / days_in_month if days_in_month > 0 else 0
    
    # Calculate how much should have been spent by now
    spent_until_today = calculations.get_total_expenses(all_transactions, current_month, current_year)
    
    # Simple check for being over/under daily budget
    remaining_daily = estimated_daily_budget - today_spending
    
    check_info['today_spending'] = today_spending
    check_info['estimated_daily_budget'] = estimated_daily_budget
    check_info['remaining_daily'] = remaining_daily
    
    # Simple daily tip/status
    if remaining_daily > 0:
        check_info['daily_tip'] = f"You are doing well today! You have {calculations.format_amount(remaining_daily)} remaining from your estimated daily budget."
    elif today_spending > 0 and estimated_daily_budget > 0:
        check_info['daily_tip'] = f"You have spent {calculations.format_amount(today_spending)} today. You are over your estimated daily budget by {calculations.format_amount(abs(remaining_daily))}."
    else:
        check_info['daily_tip'] = "Keep tracking your expenses to get daily insights!"

    return check_info
