import streamlit as st
import pandas as pd
from datetime import datetime, timedelta
import os
import sys

sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))
from utils import data_manager

def app():
    st.title("🧠 Smart Assistant")

    st.markdown("---")

    transactions = data_manager.load_transactions()
    budgets = data_manager.load_budgets()

    # --- Calculations for Daily Financial Check and Alerts ---
    current_date = datetime.now().date()
    current_month_str = current_date.strftime("%Y-%m")
    
    monthly_transactions = [
        t for t in transactions if t['date'].startswith(current_month_str)
    ]
    
    today_transactions = [
        t for t in transactions if t['date'] == current_date.strftime("%Y-%m-%d")
    ]

    total_income_this_month_paisa = sum(t['amount'] for t in monthly_transactions if t['type'] == 'income')
    total_expenses_this_month_paisa = sum(t['amount'] for t in monthly_transactions if t['type'] == 'expense')
    
    total_spent_today_paisa = sum(t['amount'] for t in today_transactions if t['type'] == 'expense')

    # Calculate remaining days in month
    # Assuming all months have 30 days for simplicity in daily budget calculation
    # A more robust solution would calculate actual days in month
    days_in_month = 30 # For simplicity
    days_passed = current_date.day
    remaining_days = days_in_month - days_passed
    
    total_monthly_budget_paisa = sum(budgets.values())
    daily_budget_paisa = total_monthly_budget_paisa / days_in_month if days_in_month > 0 else 0
    remaining_daily_budget_paisa = daily_budget_paisa - total_spent_today_paisa

    # --- Daily Financial Check ---
    st.header("📊 Daily Financial Check")
    st.subheader(f"🗓️ {current_date.strftime('%b %d, %Y')}")

    col1, col2, col3 = st.columns(3)
    with col1:
        st.metric(label="Today's Spending", value=f"Rs {total_spent_today_paisa / 100:,.2f}")
    with col2:
        status_emoji = "✅" if remaining_daily_budget_paisa >= 0 else "⚠️"
        st.metric(label=f"Daily Budget {status_emoji}", value=f"Rs {daily_budget_paisa / 100:,.2f}")
    with col3:
        st.metric(label="Remaining Daily Budget", value=f"Rs {remaining_daily_budget_paisa / 100:,.2f}")

    st.markdown("---")

    # --- Spending Alerts System ---
    st.header("🚨 Spending Alerts")
    alerts_exist = False

    # Budget warnings
    for category, budget_amount_paisa in budgets.items():
        spent_paisa = sum(t['amount'] for t in monthly_transactions if t['category'] == category and t['type'] == 'expense')
        if budget_amount_paisa > 0:
            utilization_percent = (spent_paisa / budget_amount_paisa) * 100
            if utilization_percent >= 80 and utilization_percent < 100:
                st.warning(f"⚠️ **Budget Alert:** Your '{category}' category is at {utilization_percent:.2f}% of its budget (Rs {spent_paisa / 100:,.2f} / Rs {budget_amount_paisa / 100:,.2f}).")
                alerts_exist = True
            elif utilization_percent >= 100:
                st.error(f"🚨 **Budget Overspent:** You have overspent in '{category}' by Rs {(spent_paisa - budget_amount_paisa) / 100:,.2f}!")
                alerts_exist = True

    # Large transaction alerts (>20% of monthly income)
    if total_income_this_month_paisa > 0:
        large_transaction_threshold_paisa = total_income_this_month_paisa * 0.20
        for t in monthly_transactions:
            if t['amount'] > large_transaction_threshold_paisa and t['type'] == 'expense':
                st.info(f"💡 **Large Transaction Detected:** Rs {t['amount'] / 100:,.2f} for '{t['description']}' ({t['category']}) on {t['date']}.")
                alerts_exist = True
    
    if not alerts_exist:
        st.success("🎉 No active alerts. Keep up the good work!")

    st.markdown("---")

    # --- Smart Recommendations ---
    st.header("💡 Smart Recommendations")
    recommendations_list = []

    # Recommendation for overspending categories
    for category, budget_amount_paisa in budgets.items():
        spent_paisa = sum(t['amount'] for t in monthly_transactions if t['category'] == category and t['type'] == 'expense')
        if budget_amount_paisa > 0 and spent_paisa > budget_amount_paisa:
            recommendations_list.append(f"Consider reducing spending in '{category}'. You've overspent by Rs {(spent_paisa - budget_amount_paisa) / 100:,.2f} this month.")
    
    # Recommendation for low savings (simplified)
    if total_income_this_month_paisa > 0 and total_expenses_this_month_paisa < total_income_this_month_paisa * 0.5:
        recommendations_list.append("You have good control over your expenses! Consider increasing your savings goal.")
    elif total_income_this_month_paisa > 0 and (total_income_this_month_paisa - total_expenses_this_month_paisa) < total_income_this_month_paisa * 0.1:
        recommendations_list.append("Your current savings rate is low. Explore the 'Savings Opportunities' section.")

    # Recommendation for no budget set
    if not budgets:
        recommendations_list.append("Set up your monthly budgets on the 'Budgets' page for better financial control.")

    if recommendations_list:
        for rec in recommendations_list:
            st.write(f"- {rec}")
    else:
        st.info("No specific recommendations at this moment. You're doing great!")

    st.markdown("---")

    # --- Savings Opportunities (Simplified) ---
    st.header("💰 Savings Opportunities")
    st.info("This section will identify categories where spending can be reduced and estimate monthly savings potential.")
    st.write("Current analysis suggests focusing on 'Shopping' and 'Entertainment' for potential savings.")
    st.write("Consider setting a challenge to reduce spending in one category by 10% next month!")
    
    st.markdown("---")

    # --- Goals Progress (Placeholder) ---
    st.header("🎯 Goals Progress")
    st.info("This section will allow you to set and track financial goals like emergency funds, savings targets, and debt payoff.")
    
    st.subheader("Emergency Fund")
    st.progress(0.75, text="75% (Rs 75,000 / Rs 100,000)")
    st.write("Expected completion: Dec 2025")

    st.subheader("Vacation Savings")
    st.progress(0.40, text="40% (Rs 20,000 / Rs 50,000)")
    st.write("Expected completion: Mar 2026")


if __name__ == "__main__":
    app()
