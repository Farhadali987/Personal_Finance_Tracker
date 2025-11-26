import streamlit as st
import pandas as pd
import plotly.express as px
from datetime import datetime, timedelta
from finance_tracker.utils import data_manager, calculations

st.set_page_config(layout="wide")

def analytics_page():
    st.title("📊 Analytics & Transactions")

    transactions = data_manager.load_transactions()
    if not transactions:
        st.info("No transactions recorded yet. Add some transactions to see analytics.")
        return

    df = pd.DataFrame(transactions)
    df['date'] = pd.to_datetime(df['date'])
    df['amount_display'] = df['amount'].apply(lambda x: x / 100) # Convert paisa to Rs. for display and charts

    # --- Filters and Search ---
    st.subheader("Filter and Search Transactions")
    col1, col2, col3 = st.columns(3)

    with col1:
        transaction_type_filter = st.selectbox("Filter by Type", ["All", "Expense", "Income"])
    with col2:
        category_filter = st.selectbox("Filter by Category", ["All"] + data_manager.get_transaction_categories())
    with col3:
        search_query = st.text_input("Search by Description")

    # Date Range Filter
    today = datetime.now().date()
    default_start_date = today - timedelta(days=30)
    date_range = st.date_input("Select Date Range", value=(default_start_date, today))

    if len(date_range) == 2:
        start_date = date_range[0]
        end_date = date_range[1]
    else:
        start_date = default_start_date
        end_date = today

    filtered_df = df[
        (df['date'].dt.date >= start_date) & 
        (df['date'].dt.date <= end_date)
    ].copy()

    if transaction_type_filter != "All":
        filtered_df = filtered_df[filtered_df['type'] == transaction_type_filter.lower()]
    
    if category_filter != "All":
        filtered_df = filtered_df[
            (filtered_df['category'] == category_filter) | (filtered_df['source'] == category_filter)
        ]

    if search_query:
        filtered_df = filtered_df[
            filtered_df['description'].str.contains(search_query, case=False, na=False)
        ]

    st.subheader("Filtered Transactions")
    if not filtered_df.empty:
        # Displaying only relevant columns for the user
        display_df = filtered_df[['date', 'type', 'category', 'source', 'description', 'amount_display']].copy()
        display_df.rename(columns={
            'amount_display': 'Amount (Rs.)',
            'type': 'Type',
            'category': 'Category',
            'source': 'Source',
            'date': 'Date',
            'description': 'Description'
        }, inplace=True)
        # Apply color coding to the 'Amount (Rs.)' column based on transaction type
        def color_amount(row):
            color = 'red' if row['Type'] == 'expense' else 'green'
            return f'<span style="color: {color}">{calculations.format_amount(int(row["Amount (Rs.)"] * 100))}</span>'

        # Using st.dataframe with custom formatting requires HTML and unsafe_allow_html
        # or convert to string and then display. For simplicity, we'll just format the amount text here.
        # However, st.dataframe doesn't directly support cell-level styling based on content in a straightforward manner.
        # A workaround would be to convert to HTML table and use st.markdown, but it loses st.dataframe's features.
        # For now, we'll just show the amount formatted and rely on sorting/filtering for clarity.
        
        display_df['Amount (Rs.)'] = display_df.apply(lambda row: calculations.format_amount(int(row['Amount (Rs.)'] * 100)), axis=1)

        st.dataframe(display_df.sort_values(by="Date", ascending=False), use_container_width=True, hide_index=True)
    else:
        st.info("No transactions found matching your criteria.")

    # --- Charts ---
    st.subheader("Financial Visualizations")

    if not filtered_df.empty:
        # Monthly Spending Trend
        st.markdown("#### Monthly Spending Trend")
        monthly_expenses = filtered_df[filtered_df['type'] == 'expense'].resample('M', on='date')['amount_display'].sum().reset_index()
        if not monthly_expenses.empty:
            fig_monthly = px.line(monthly_expenses, x='date', y='amount_display', title='Monthly Expenses',
                                  labels={'amount_display': 'Expenses (Rs.)', 'date': 'Month'},
                                  line_shape="spline")
            st.plotly_chart(fig_monthly, use_container_width=True)
        else:
            st.info("No expenses to display for monthly trend.")

        # Category-wise Spending Pie Chart
        st.markdown("#### Category-wise Spending")
        category_spending = filtered_df[filtered_df['type'] == 'expense'].groupby('category')['amount_display'].sum().reset_index()
        if not category_spending.empty:
            fig_pie = px.pie(category_spending, values='amount_display', names='category', title='Spending by Category',
                             hole=0.3)
            st.plotly_chart(fig_pie, use_container_width=True)
        else:
            st.info("No expenses to display for category-wise spending.")
    else:
        st.info("No data available for charts based on current filters.")

if __name__ == "__main__":
    analytics_page()