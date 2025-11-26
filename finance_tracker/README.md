# Personal Finance Tracker (Streamlit Web App)

This is a Streamlit-based web application for tracking personal finances, converted from a CLI-based project. It allows users to manage transactions, set budgets, view analytics, receive smart alerts and recommendations, and manage data (export, import, backup).

## Features

-   **Dashboard**: Overview of current month's income, expenses, balance, quick insights, and recent transactions.
-   **Add Transaction**: Easily add new income or expense records with categories, descriptions, and dates.
-   **Budgets**: Set monthly budgets for different expense categories and track utilization with visual progress bars.
-   **Analytics**: View all transactions with robust filtering and searching, and visualize spending patterns with charts (monthly trends, category breakdown).
-   **Smart Assistant & Alerts**: Get daily financial checks, proactive alerts for overspending or large transactions, and personalized recommendations.
-   **Data Management**: Export data to CSV/JSON, import transactions from CSV, and create/restore backups of your financial data.

## Tech Stack

-   **Language**: Python 3.9+
-   **Web Framework**: Streamlit
-   **Data Manipulation**: Pandas
-   **Charting**: Plotly
-   **Storage**: JSON files (transactions.json, budgets.json)

## Installation

1.  **Clone the repository (if applicable):**
    ```bash
    # Assuming you are in the parent directory where this finance_tracker folder will reside
    # git clone <repository-url>
    ```

2.  **Navigate to the project directory:**
    ```bash
    cd finance_tracker
    ```

3.  **Create and activate a virtual environment (recommended):**
    ```bash
    python -m venv venv
    # On Windows
    .\venv\Scripts\activate
    # On macOS/Linux
    source venv/bin/activate
    ```

4.  **Install dependencies:**
    ```bash
    pip install -r requirements.txt
    ```

## Running the Application

1.  **Ensure your virtual environment is activated.**

2.  **Run the Streamlit application:**
    ```bash
    streamlit run app.py
    ```

3.  **Access the App:**
    The application will open in your web browser, usually at `http://localhost:8501`.

## Project Structure

```
finance_tracker/
├── app.py                    # Main dashboard and entry point
├── pages/
│   ├── 1_Transactions.py       # Page for adding transactions
│   ├── 2_Budgets.py            # Page for budget management
│   ├── 3_Analytics.py          # Page for analytics and transaction viewing
│   ├── 4_Alerts.py             # Page for smart assistant and alerts
│   └── 5_Settings.py           # Page for data export, import, and backup
├── utils/
│   ├── data_manager.py         # Handles loading/saving data to JSON files
│   ├── calculations.py         # Financial calculation utilities
│   └── alerts.py               # Logic for generating smart alerts and recommendations
├── data/
│   ├── transactions.json       # Stores all transaction records
│   ├── budgets.json            # Stores budget allocations
│   └── settings.json           # Stores application settings (future use)
├── backups/                  # Directory for data backups
├── requirements.txt          # Python dependencies
└── README.md                 # Project documentation
```

## How to Use

-   **Dashboard**: Get a quick overview of your financial status.
-   **Transactions**: Use the form to record new income or expenses.
-   **Budgets**: Set spending limits for categories. View how much you've spent against your budget.
-   **Analytics**: Explore your transactions with filters and charts.
-   **Smart Assistant**: Receive personalized alerts and financial advice.
-   **Data Management**: Export your data, import from CSV, or create backups.

Enjoy tracking your finances!
