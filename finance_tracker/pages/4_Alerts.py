import streamlit as st
from datetime import datetime
import pandas as pd
from finance_tracker.utils import data_manager, calculations, alerts

st.set_page_config(layout="wide")

def alerts_page():
    st.title("💡 Smart Assistant & Alerts")

    transactions = data_manager.load_transactions()
    budgets = data_manager.load_budgets()

    if not transactions:
        st.info("No transactions yet. Add some to get personalized insights and alerts!")
        return

    # --- Daily Financial Check ---
    st.subheader("📊 Daily Financial Check")
    daily_check_info = alerts.get_daily_financial_check(transactions, budgets)
    
    col1, col2, col3 = st.columns(3)
    with col1:
        st.metric(
            label="Today's Spending", 
            value=calculations.format_amount(daily_check_info.get('today_spending', 0))
        )
    with col2:
        st.metric(
            label="Estimated Daily Budget", 
            value=calculations.format_amount(daily_check_info.get('estimated_daily_budget', 0))
        )
    with col3:
        remaining_daily_amount = daily_check_info.get('remaining_daily', 0)
        st.metric(
            label="Remaining Daily Budget", 
            value=calculations.format_amount(abs(remaining_daily_amount)),
            delta=calculations.format_amount(remaining_daily_amount) if remaining_daily_amount != 0 else None,
            delta_color="normal" if remaining_daily_amount >= 0 else "inverse"
        )
    
    if 'daily_tip' in daily_check_info:
        if daily_check_info['remaining_daily'] >= 0:
            st.success(f"**Tip for the day:** {daily_check_info['daily_tip']}")
        else:
            st.warning(f"**Heads up!** {daily_check_info['daily_tip']}")

    # --- Active Alerts ---
    st.subheader("🚨 Active Alerts")
    budget_alerts = alerts.get_budget_alerts(transactions, budgets)
    large_transaction_alerts = alerts.get_large_transaction_alerts(transactions)

    all_active_alerts = budget_alerts + large_transaction_alerts

    if all_active_alerts:
        for alert in all_active_alerts:
            st.markdown(f"- {alert}")
    else:
        st.info("No active alerts at the moment. Keep up the good work!")

    # --- Smart Recommendations ---
    st.subheader("💡 Smart Recommendations")
    recommendations = alerts.get_recommendations(transactions, budgets)

    if recommendations:
        for rec in recommendations:
            st.markdown(f"- {rec}")
    else:
        st.info("No specific recommendations at this time. Your finances look well-managed!")

    # --- Goals Progress (Placeholder for now) ---
    st.subheader("🎯 Financial Goals Progress")
    st.info("Financial goals tracking feature coming soon! You can set goals like 'Emergency Fund', 'Vacation Savings', etc.")
    # Example for how it might look
    # st.progress(0.8, text="Emergency Fund [80% (Rs 80,000 / Rs 100,000)]")
    # st.progress(0.4, text="Vacation Savings [40% (Rs 20,000 / Rs 50,000)]")


if __name__ == "__main__":
    alerts_page()