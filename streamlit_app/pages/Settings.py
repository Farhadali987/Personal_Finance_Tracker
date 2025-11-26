import streamlit as st
import os
import sys

sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))
from utils import data_manager

def app():
    st.title("⚙️ Settings")

    st.markdown("---")

    st.header("General Settings")
    st.info("No specific settings implemented yet. This section can be expanded in the future.")
    # Example of a future setting:
    # default_currency = st.selectbox("Default Currency", ["Rs", "$", "€"])
    # if st.button("Save Currency Setting"):
    #     st.success(f"Default currency set to {default_currency}")

    st.markdown("---")

    st.header("Data Management & Cleanup")
    st.warning("🚨 **Caution:** The following actions will permanently alter or delete your financial data. Proceed with care.")

    if st.button("Clear All Transactions", help="Deletes all recorded transactions."):
        if st.checkbox("I understand this will permanently delete ALL transactions and cannot be undone."):
            data_manager.save_transactions([])
            st.success("All transactions cleared successfully!")
            st.rerun() # Rerun to reflect changes
        else:
            st.info("Please confirm to clear transactions.")

    if st.button("Clear All Budgets", help="Deletes all set budgets."):
        if st.checkbox("I understand this will permanently delete ALL budgets and cannot be undone."):
            data_manager.save_budgets({})
            st.success("All budgets cleared successfully!")
            st.rerun() # Rerun to reflect changes
        else:
            st.info("Please confirm to clear budgets.")

    st.markdown("---")

    st.header("About")
    st.write("Personal Finance Tracker Streamlit App")
    st.write("Version: 1.0.0")
    st.write("Developed by Your Name/Company") # Placeholder
    st.write("This application helps you manage your expenses, income, and budgets.")

if __name__ == "__main__":
    app()
