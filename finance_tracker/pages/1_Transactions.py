import streamlit as st
from datetime import datetime
from finance_tracker.utils import data_manager
from finance_tracker.utils import calculations

st.set_page_config(layout="wide")

def add_transaction_page():
    st.title("➕ Add New Transaction")

    transaction_type = st.radio("Select Transaction Type:", ("Expense", "Income"))

    with st.form("transaction_form", clear_on_submit=True):
        col1, col2 = st.columns(2)
        with col1:
            amount = st.number_input("Amount (in Rs.)", min_value=0.01, format="%.2f")
            description = st.text_input("Description (optional)")
        with col2:
            current_date = datetime.now().date()
            date = st.date_input("Date", value=current_date)
            
            if transaction_type == "Expense":
                category = st.selectbox("Category", data_manager.get_transaction_categories(type="expense"))
                source = None
            else:
                source = st.selectbox("Source", data_manager.get_transaction_categories(type="income"))
                category = None
        
        submitted = st.form_submit_button("Add Transaction")

        if submitted:
            if amount <= 0:
                st.error("Amount must be greater than zero.")
            else:
                # Convert amount to paisa/cents for storage
                amount_paisa = int(amount * 100)
                
                new_transaction = {
                    "id": datetime.now().strftime("%Y%m%d%H%M%S%f"), # Unique ID
                    "type": transaction_type.lower(),
                    "amount": amount_paisa,
                    "category": category,
                    "source": source,
                    "description": description,
                    "date": date.strftime("%Y-%m-%d")
                }
                data_manager.add_transaction(new_transaction)
                st.success(f"{transaction_type} of {calculations.format_amount(amount_paisa)} added successfully!")
                st.experimental_rerun()

if __name__ == "__main__":
    add_transaction_page()