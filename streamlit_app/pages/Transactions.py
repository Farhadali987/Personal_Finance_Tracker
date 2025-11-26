import streamlit as st
import pandas as pd
from datetime import datetime
import os
import sys

sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))
from utils import data_manager

def app():
    st.title("💸 Transactions")

    st.markdown("---")

    # --- Add Transaction Section ---
    st.header("Add New Transaction")
    
    transaction_type = st.radio("Select Transaction Type", ["Expense", "Income"])

    with st.form("add_transaction_form", clear_on_submit=True):
        amount = st.number_input("Amount (in Rs)", min_value=0.01, format="%.2f")
        description = st.text_input("Description")
        date = st.date_input("Date", datetime.now())

        if transaction_type == "Expense":
            categories = data_manager.get_transaction_categories(type="expense")
            category = st.selectbox("Category", categories)
        else:
            categories = data_manager.get_transaction_categories(type="income")
            category = st.selectbox("Source", categories)
        
        submitted = st.form_submit_button("Add Transaction")

        if submitted:
            if amount and description and category and date:
                amount_paisa = int(amount * 100) # Store as paisa
                transaction_data = {
                    "date": date.strftime("%Y-%m-%d"),
                    "type": transaction_type.lower(),
                    "category": category,
                    "amount": amount_paisa,
                    "description": description
                }
                data_manager.add_transaction(transaction_data)
                st.success("Transaction added successfully!")
            else:
                st.error("Please fill in all fields.")

    st.markdown("---")

    # --- View Transactions Section ---
    st.header("View All Transactions")

    transactions = data_manager.load_transactions()

    if transactions:
        df = pd.DataFrame(transactions)
        df['date'] = pd.to_datetime(df['date'])
        df['amount_display'] = df['amount'].apply(lambda x: f"Rs {x / 100:,.2f}")

        # Filters
        st.sidebar.subheader("Transaction Filters")
        all_categories = data_manager.get_transaction_categories(type="all")
        filter_category = st.sidebar.multiselect("Filter by Category", all_categories, default=[])
        filter_type = st.sidebar.radio("Filter by Type", ["All", "Expense", "Income"])
        
        start_date = st.sidebar.date_input("Start Date", value=df['date'].min())
        end_date = st.sidebar.date_input("End Date", value=df['date'].max())

        filtered_df = df[(df['date'] >= pd.to_datetime(start_date)) & (df['date'] <= pd.to_datetime(end_date))]

        if filter_category:
            filtered_df = filtered_df[filtered_df['category'].isin(filter_category)]
        
        if filter_type != "All":
            filtered_df = filtered_df[filtered_df['type'] == filter_type.lower()]

        st.dataframe(filtered_df[['date', 'type', 'category', 'description', 'amount_display']]
                     .sort_values(by="date", ascending=False)
                     .reset_index(drop=True),
                     use_container_width=True)
    else:
        st.info("No transactions to display yet. Add some transactions above!")

if __name__ == "__main__":
    app()