import streamlit as st
import pandas as pd
from datetime import datetime
import os
import sys

sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))
from utils import data_manager

def app():
    st.title("💰 Budgets")

    st.markdown("---")

    # --- Set Budget Section ---
    st.header("Set Monthly Budget")
    
    with st.form("set_budget_form", clear_on_submit=True):
        expense_categories = data_manager.get_transaction_categories(type="expense")
        category = st.selectbox("Select Category", expense_categories)
        amount = st.number_input("Monthly Budget Amount (in Rs)", min_value=0.01, format="%.2f")
        
        submitted = st.form_submit_button("Set Budget")

        if submitted:
            if amount and category:
                amount_paisa = int(amount * 100) # Store as paisa
                budgets = data_manager.load_budgets()
                budgets[category] = amount_paisa
                data_manager.save_budgets(budgets)
                st.success(f"Budget of Rs {amount:,.2f} set for {category}!")
            else:
                st.error("Please fill in all fields.")

    st.markdown("---")

    # --- Budget Overview Section ---
    st.header("Monthly Budget Overview")

    all_transactions = data_manager.load_transactions()
    current_month_str = datetime.now().strftime("%Y-%m")
    
    # Filter transactions for the current month
    monthly_expenses = [
        t for t in all_transactions 
        if t['type'] == 'expense' and t['date'].startswith(current_month_str)
    ]

    budgets = data_manager.load_budgets()

    if not budgets:
        st.info("No budgets set yet. Use the form above to set your monthly budgets.")
        return

    budget_data = []
    total_monthly_budget_paisa = 0
    total_spent_paisa = 0
    categories_over_budget = []

    for category, budget_amount_paisa in budgets.items():
        spent_paisa = sum(t['amount'] for t in monthly_expenses if t['category'] == category)
        remaining_paisa = budget_amount_paisa - spent_paisa
        utilization_percent = (spent_paisa / budget_amount_paisa * 100) if budget_amount_paisa > 0 else 0

        status = "OK"
        if utilization_percent >= 100:
            status = "Over"
            categories_over_budget.append(category)
        elif utilization_percent >= 70:
            status = "Warning"
        
        budget_data.append({
            "Category": category,
            "Budget": f"Rs {budget_amount_paisa / 100:,.2f}",
            "Spent": f"Rs {spent_paisa / 100:,.2f}",
            "Remaining": f"Rs {remaining_paisa / 100:,.2f}",
            "Utilization (%)": f"{utilization_percent:.2f}%",
            "Status": status
        })
        
        total_monthly_budget_paisa += budget_amount_paisa
        total_spent_paisa += spent_paisa

    df_budgets = pd.DataFrame(budget_data)
    st.dataframe(df_budgets, use_container_width=True)

    st.markdown("---")
    st.subheader("Overall Monthly Budget Summary")
    
    overall_remaining_paisa = total_monthly_budget_paisa - total_spent_paisa
    overall_utilization_percent = (total_spent_paisa / total_monthly_budget_paisa * 100) if total_monthly_budget_paisa > 0 else 0

    col1, col2, col3 = st.columns(3)
    with col1:
        st.metric(label="Total Budget", value=f"Rs {total_monthly_budget_paisa / 100:,.2f}")
    with col2:
        st.metric(label="Total Spent", value=f"Rs {total_spent_paisa / 100:,.2f}")
    with col3:
        st.metric(label="Total Remaining", value=f"Rs {overall_remaining_paisa / 100:,.2f}")
    
    st.progress(min(100, int(overall_utilization_percent)), text=f"Overall Utilization: {overall_utilization_percent:.2f}%")

    if categories_over_budget:
        st.warning(f"⚠️ You are over budget in the following categories: {', '.join(categories_over_budget)}")
    elif overall_utilization_percent >= 90:
        st.info("You are close to reaching your overall budget limit.")
    elif overall_utilization_percent < 70:
        st.success("Your overall spending is well within budget. Keep it up!")

if __name__ == "__main__":
    app()
