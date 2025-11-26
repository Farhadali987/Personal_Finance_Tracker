import streamlit as st
import pandas as pd
import plotly.express as px
from datetime import datetime
import os
import sys

sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))
from utils import data_manager

def app():
    st.title("📈 Financial Analytics")

    st.markdown("---")

    transactions = data_manager.load_transactions()

    if not transactions:
        st.info("No transactions to analyze yet. Add some transactions on the Transactions page.")
        return

    df = pd.DataFrame(transactions)
    df['date'] = pd.to_datetime(df['date'])
    df['amount_rupees'] = df['amount'] / 100 # Convert paisa to rupees for display/analysis

    st.header("Expense Distribution by Category")
    expense_df = df[df['type'] == 'expense']
    if not expense_df.empty:
        expense_by_category = expense_df.groupby('category')['amount_rupees'].sum().reset_index()
        fig_pie = px.pie(expense_by_category, values='amount_rupees', names='category', title='Expense Categories')
        st.plotly_chart(fig_pie, use_container_width=True)
    else:
        st.info("No expenses to display.")

    st.markdown("---")

    st.header("Income vs. Expense Trend (Monthly)")
    df['month'] = df['date'].dt.to_period('M').astype(str)
    
    monthly_summary = df.groupby(['month', 'type'])['amount_rupees'].sum().unstack(fill_value=0)
    
    if 'income' not in monthly_summary.columns:
        monthly_summary['income'] = 0
    if 'expense' not in monthly_summary.columns:
        monthly_summary['expense'] = 0
        
    monthly_summary = monthly_summary.reset_index()
    
    fig_line = px.line(monthly_summary, x='month', y=['income', 'expense'], 
                       title='Monthly Income vs. Expense',
                       labels={'value':'Amount (Rs)', 'month':'Month'})
    fig_line.update_traces(mode='lines+markers')
    st.plotly_chart(fig_line, use_container_width=True)

    st.markdown("---")

    st.header("Top 5 Expense Categories")
    if not expense_df.empty:
        top_expenses = expense_df.groupby('category')['amount_rupees'].sum().nlargest(5).reset_index()
        fig_bar = px.bar(top_expenses, x='category', y='amount_rupees', 
                         title='Top 5 Expense Categories',
                         labels={'amount_rupees':'Total Amount (Rs)', 'category':'Category'})
        st.plotly_chart(fig_bar, use_container_width=True)
    else:
        st.info("No expenses to display top categories.")

if __name__ == "__main__":
    app()
