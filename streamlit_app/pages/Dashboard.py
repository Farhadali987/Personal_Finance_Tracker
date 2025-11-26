import streamlit as st
from datetime import datetime
import pandas as pd
import os
import sys

sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))
from utils import data_manager

def app():
    st.title("📊 Dashboard")

    st.markdown("### Your Financial Overview")

    transactions = data_manager.load_transactions()
    
    current_month = datetime.now().strftime("%Y-%m")
    
    monthly_transactions = [
        t for t in transactions if t['date'].startswith(current_month)
    ]

    total_income_paisa = sum(t['amount'] for t in monthly_transactions if t['type'] == 'income')
    total_expenses_paisa = sum(t['amount'] for t in monthly_transactions if t['type'] == 'expense')
    current_balance_paisa = total_income_paisa - total_expenses_paisa

    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.metric(label="Total Income (Current Month)", value=f"Rs {total_income_paisa / 100:,.2f}")
    with col2:
        st.metric(label="Total Expenses (Current Month)", value=f"Rs {total_expenses_paisa / 100:,.2f}")
    with col3:
        st.metric(label="Current Balance", value=f"Rs {current_balance_paisa / 100:,.2f}")
    
    st.markdown("---")

    st.subheader("Recent Transactions")
    if monthly_transactions:
        df_transactions = pd.DataFrame(monthly_transactions)
        df_transactions['amount'] = df_transactions['amount'].apply(lambda x: f"Rs {x / 100:,.2f}")
        st.dataframe(df_transactions.sort_values(by="date", ascending=False).head(10))
    else:
        st.info("No transactions recorded for the current month yet.")
    
    st.subheader("Budget Summary (Current Month)")
    budgets = data_manager.load_budgets()
    if budgets:
        # Placeholder for budget summary
        st.info("Budget summary will be displayed here.")
    else:
        st.info("No budgets set yet. Go to the Budgets page to set your monthly budgets.")

if __name__ == "__main__":
    app()