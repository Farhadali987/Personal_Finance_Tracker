import streamlit as st
import os

st.set_page_config(layout="wide")

# Custom CSS for better styling
st.markdown("""
    <style>
    .reportview-container .main .block-container{
        padding-top: 2rem;
        padding-right: 2rem;
        padding-left: 2rem;
        padding-bottom: 2rem;
    }
    .css-1d391kg { # Sidebar width
        width: 250px;
    }
    .sidebar .sidebar-content {
        width: 250px;
    }
    .stButton>button {
        width: 100%;
    }
    </style>
    """, unsafe_allow_html=True)

st.sidebar.title("Personal Finance Tracker")
st.sidebar.markdown("Manage your money effectively.")

# Navigation
PAGES = {
    "Dashboard": "Dashboard",
    "Transactions": "Transactions",
    "Budgets": "Budgets",
    "Analytics": "Analytics",
    "Smart Assistant": "Smart_Assistant",
    "Data Management": "Data_Management",
    "Settings": "Settings"
}

selection = st.sidebar.radio("Go to", list(PAGES.keys()))

# Dynamically import and run the selected page
if selection == "Dashboard":
    from pages import Dashboard
    Dashboard.app()
elif selection == "Transactions":
    from pages import Transactions
    Transactions.app()
elif selection == "Budgets":
    from pages import Budgets
    Budgets.app()
elif selection == "Analytics":
    from pages import Analytics
    Analytics.app()
elif selection == "Smart Assistant":
    from pages import Smart_Assistant
    Smart_Assistant.app()
elif selection == "Data Management":
    from pages import Data_Management
    Data_Management.app()
elif selection == "Settings":
    from pages import Settings
    Settings.app()