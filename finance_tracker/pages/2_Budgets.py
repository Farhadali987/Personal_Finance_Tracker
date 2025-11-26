import streamlit as st
from datetime import datetime
import pandas as pd
from finance_tracker.utils import data_manager, calculations

st.set_page_config(layout="wide")

def budgets_page():
    st.title("💰 Monthly Budgets")

    current_month = datetime.now().month
    current_year = datetime.now().year

    st.subheader(f"Set Budget for {datetime.now().strftime('%B %Y')}")

    with st.form("set_budget_form", clear_on_submit=True):
        col1, col2 = st.columns(2)
        with col1:
            category = st.selectbox("Category", data_manager.get_transaction_categories(type="expense"))
        with col2:
            budget_amount = st.number_input("Monthly Budget Amount (in Rs.)", min_value=0.01, format="%.2f")
        
        submitted = st.form_submit_button("Set Budget")

        if submitted:
            if budget_amount <= 0:
                st.error("Budget amount must be greater than zero.")
            else:
                budgets = data_manager.load_budgets()
                # Store budget per category for the current month/year
                key = f"{current_year}-{current_month:02d}-{category}"
                budgets[key] = int(budget_amount * 100) # Store in paisa
                data_manager.save_budgets(budgets)
                st.success(f"Budget of {calculations.format_amount(int(budget_amount * 100))} set for {category}!")
                st.experimental_rerun()

    st.subheader(f"Current Budget Status - {datetime.now().strftime('%B %Y')}")

    all_transactions = data_manager.load_transactions()
    monthly_transactions = calculations.get_monthly_transactions(all_transactions, current_month, current_year)
    current_month_spending = calculations.calculate_category_spending(monthly_transactions, current_month, current_year)
    
    budgets = data_manager.load_budgets()
    
    budget_data = []
    total_budget = 0
    total_spent = 0

    for budget_key, budget_paisa in budgets.items():
        year, month, category = budget_key.split('-')
        if int(year) == current_year and int(month) == current_month:
            spent_paisa = current_month_spending.get(category, 0)
            remaining_paisa = budget_paisa - spent_paisa
            utilization_percent = calculations.get_budget_utilization(budget_paisa, spent_paisa)

            status_color = "green"
            if utilization_percent >= 100:
                status_color = "red"
            elif utilization_percent >= 70:
                status_color = "orange"
            
            budget_data.append({
                "Category": category,
                "Budget": calculations.format_amount(budget_paisa),
                "Spent": calculations.format_amount(spent_paisa),
                "Remaining": calculations.format_amount(remaining_paisa),
                "Utilization": f"{utilization_percent:.2f}%",
                "Progress": utilization_percent,
                "StatusColor": status_color
            })
            total_budget += budget_paisa
            total_spent += spent_paisa

    if budget_data:
        df_budgets = pd.DataFrame(budget_data)
        
        # Custom display for progress bars and colors
        for index, row in df_budgets.iterrows():
            col1, col2, col3, col4 = st.columns([2, 2, 2, 4])
            with col1:
                st.write(row["Category"])
            with col2:
                st.markdown(f"**{row['Budget']}**")
            with col3:
                st.write(row["Spent"])
            with col4:
                progress_text = f"{row['Utilization']} ({row['Remaining']} left)"
                st.progress(min(row['Progress'] / 100, 1.0), text=progress_text) # Ensure progress is max 1.0

        st.markdown("---")
        total_remaining = total_budget - total_spent
        overall_utilization = calculations.get_budget_utilization(total_budget, total_spent)
        
        col_t1, col_t2, col_t3 = st.columns(3)
        with col_t1:
            st.metric("Total Monthly Budget", calculations.format_amount(total_budget))
        with col_t2:
            st.metric("Total Spent", calculations.format_amount(total_spent))
        with col_t3:
            st.metric("Total Remaining", calculations.format_amount(total_remaining))
        
        st.info(f"Overall Utilization: {overall_utilization:.2f}%")
        
    else:
        st.info("No budgets set for the current month. Set some budgets above!")

if __name__ == "__main__":
    budgets_page()