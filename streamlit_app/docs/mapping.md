# CLI to Streamlit Mapping

This document maps the functions from the original CLI application to their corresponding components in the Streamlit UI.

| Original CLI Function (`features/`)      | Streamlit Page / Component (`streamlit_app/`) | Notes                                                 |
| ------------------------------------------ | --------------------------------------------- | ----------------------------------------------------- |
| `transactions.py: add_transaction()`       | `pages/2_Add_Transaction.py`                  | Wrapped in two separate `st.form` for expense and income. |
| `transactions.py: list_transactions()`     | `pages/3_View_Transactions.py`                | Displayed using `st.dataframe` with added filters.    |
| `budgets.py: add_budget()`                 | `pages/4_Budgets.py`                          | Wrapped in an `st.form` to set/update budgets.        |
| `budgets.py: view_budgets()`               | `pages/4_Budgets.py`                          | Re-implemented using `st.metric` and `st.progress`.     |
| `smart_assistant.py: daily_financial_check()` | `pages/6_Alerts.py` and `pages/1_Dashboard.py` | Logic is reused to generate alerts and metrics.       |
| `data_management.py: export_transactions()`| `pages/7_Settings.py`                         | Implemented using `st.download_button` for CSV/JSON.  |
| `data_management.py: backup_data()`        | `pages/7_Settings.py`                         | Simplified backup implementation using `shutil`.      |

## Calculation Logic Preservation

The core calculation logic is preserved by reusing the functions from the original `finance_tracker/utils/calculations.py` module in the new `streamlit_app/utils/calculations.py`.

| Original Calculation Function        | Reused In Streamlit App Utility        |
| ------------------------------------ | -------------------------------------- |
| `get_total_income()`                 | `utils/calculations.py`                |
| `get_total_expenses()`               | `utils/calculations.py`                |
| `get_balance()`                      | `utils/calculations.py`                |
| `calculate_category_spending()`      | `utils/calculations.py`                |
| `get_budget_utilization()`           | `utils/calculations.py`                |
| `calculate_financial_health_score()` | `utils/calculations.py`                |
