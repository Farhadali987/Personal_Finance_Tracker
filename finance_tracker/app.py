import streamlit as st
from datetime import datetime
from finance_tracker.utils import data_manager, calculations
from finance_tracker.utils import alerts
import pandas as pd
import plotly.express as px

st.set_page_config(
    page_title="Personal Finance Tracker",
    page_icon="💰",
    layout="wide",
    initial_sidebar_state="expanded"
)

def main_dashboard():
    st.title("💰 Personal Finance Dashboard")

    transactions = data_manager.load_transactions()
    budgets = data_manager.load_budgets()

    current_month = datetime.now().month
    current_year = datetime.now().year

    # --- Financial Overview (Current Month) ---
    st.header(f"Overview for {datetime.now().strftime('%B %Y')}")

    total_income = calculations.get_total_income(transactions, current_month, current_year)
    total_expenses = calculations.get_total_expenses(transactions, current_month, current_year)
    current_balance = calculations.get_balance(transactions, current_month, current_year)

    col1, col2, col3 = st.columns(3)
    with col1:
        st.metric("Total Income", calculations.format_amount(total_income), delta_color="normal")
    with col2:
        st.metric("Total Expenses", calculations.format_amount(total_expenses), delta_color="inverse")
    with col3:
        # Determine delta for balance (e.g., vs. previous month) - placeholder for now
        # For simplicity, delta shows current balance, color based on positive/negative
        balance_delta_color = "normal" if current_balance >= 0 else "inverse"
        st.metric("Current Balance", calculations.format_amount(current_balance), delta_color=balance_delta_color)

    st.markdown("---")

    # --- Quick Insights / Alerts ---
    st.header("Quick Insights")
    
    # Daily Financial Check
    daily_check_info = alerts.get_daily_financial_check(transactions, budgets)
    st.info(f"**Today's Spending:** {calculations.format_amount(daily_check_info.get('today_spending', 0))} | "
            f"**Estimated Daily Budget:** {calculations.format_amount(daily_check_info.get('estimated_daily_budget', 0))} | "
            f"**Remaining Daily:** {calculations.format_amount(daily_check_info.get('remaining_daily', 0))}")

    # Display some immediate alerts
    budget_alerts = alerts.get_budget_alerts(transactions, budgets)
    large_transaction_alerts = alerts.get_large_transaction_alerts(transactions)
    
    if budget_alerts or large_transaction_alerts:
        st.warning("Active Alerts:")
        for alert in budget_alerts + large_transaction_alerts:
            st.markdown(f"- {alert}")
    else:
        st.success("No critical alerts for this month so far!")

    st.markdown("---")

    # --- Spending Breakdown (Pie Chart) ---
    st.header("Current Month's Spending Breakdown")
    if transactions:
        df_transactions = pd.DataFrame(transactions)
        df_transactions['date'] = pd.to_datetime(df_transactions['date'])
        
        monthly_expenses_df = df_transactions[
            (df_transactions['type'] == 'expense') &
            (df_transactions['date'].dt.month == current_month) &
            (df_transactions['date'].dt.year == current_year)
        ].copy()
        monthly_expenses_df['amount_display'] = monthly_expenses_df['amount'].apply(lambda x: x / 100)

        category_spending = monthly_expenses_df.groupby('category')['amount_display'].sum().reset_index()

        if not category_spending.empty:
            fig_pie = px.pie(category_spending, values='amount_display', names='category', title='Spending by Category',
                             hole=0.3)
            st.plotly_chart(fig_pie, use_container_width=True)
        else:
            st.info("No expenses recorded for the current month to show a breakdown.")
    else:
        st.info("No transactions to display spending breakdown.")
    
    st.markdown("---")

    # --- Recent Transactions ---
    st.header("Recent Transactions")
    if transactions:
        df_recent = pd.DataFrame(transactions)
        df_recent['date'] = pd.to_datetime(df_recent['date'])
        df_recent = df_recent.sort_values(by='date', ascending=False).head(5) # Show last 5 transactions
        df_recent['amount_display'] = df_recent['amount'].apply(lambda x: calculations.format_amount(x))
        df_recent['category_source'] = df_recent.apply(lambda row: row['category'] if row['type'] == 'expense' else row['source'], axis=1)

        display_cols = ['date', 'type', 'category_source', 'description', 'amount_display']
        st.dataframe(df_recent[display_cols].rename(columns={
            'date': 'Date',
            'type': 'Type',
            'category_source': 'Category/Source',
            'description': 'Description',
            'amount_display': 'Amount'
        }), use_container_width=True, hide_index=True)
    else:
        st.info("No recent transactions to display.")


if __name__ == "__main__":
    main_dashboard()