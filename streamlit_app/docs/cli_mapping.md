# CLI Function to Streamlit Component Mapping

This document provides a traceability map between the original CLI functions and their corresponding implementations or wrappers within the Streamlit web application. This ensures adherence to the strict requirement of preserving CLI logic while adapting the I/O layer for Streamlit.

---

## `finance_tracker/utils/data_manager.py` (CLI Original)

**Description:** Core data persistence and loading/saving functions.
**Mapped to Streamlit:** `streamlit_app/utils/data_manager.py` (exact copy with `DATA_DIR` adjusted). All other Streamlit components import and use this `data_manager`.

---

## `features/transactions/transactions.py` (CLI Original)

| CLI Function (`transactions.py`) | Streamlit Wrapper (`cli_logic_wrapper.py`) | Streamlit Page/Component | Notes |
| :------------------------------- | :----------------------------------------- | :----------------------- | :---- |
| `add_transaction()`              | `wrap_add_transaction()`                   | `pages/2_Add_Transaction.py` | Wrapped function takes inputs as parameters and returns status/message. |
| `list_transactions()`            | `wrap_list_transactions()`                 | `pages/1_Dashboard.py` <br> `pages/3_View_Transactions.py` | Wrapped function returns list of transactions and summary data. |

---

## `features/budgets/budgets.py` (CLI Original)

| CLI Function (`budgets.py`)    | Streamlit Wrapper (`cli_logic_wrapper.py`) | Streamlit Page/Component | Notes |
| :------------------------------- | :----------------------------------------- | :----------------------- | :---- |
| `add_budget()`                   | `wrap_add_budget()`                        | `pages/4_Budgets.py` | Wrapped function takes inputs as parameters and returns status/message. <br>**Note:** CLI's budget storage is per-category, not month-specific. UI will reflect this limitation. |
| `load_monthly_transactions()`    | `wrap_load_monthly_transactions()`         | `utils/calculations.py` <br> `cli_logic_wrapper.py` (internal use) | Wrapped function returns monthly expenses. Used by `wrap_view_budgets` and analytics helpers. |
| `view_budgets()`                 | `wrap_view_budgets()`                      | `utils/calculations.py` (via `get_budget_summary_for_month`) <br> `pages/1_Dashboard.py` <br> `pages/4_Budgets.py` | Wrapped function returns budget data, overall summary, and over-budget categories. |
| `budget_menu()`                  | N/A (CLI menu loop)                        | `app.py` (Sidebar Navigation) | Replaced by Streamlit's multi-page navigation. |

---

## `features/smart_assistant/assistant.py` (CLI Original)

| CLI Function (`assistant.py`)    | Streamlit Wrapper (`cli_logic_wrapper.py`) | Streamlit Page/Component | Notes |
| :------------------------------- | :----------------------------------------- | :----------------------- | :---- |
| `get_month_days()`               | `wrap_get_month_days()`                    | `cli_logic_wrapper.py` (internal use) | Pure logic function, directly wrapped and used internally. |
| `daily_financial_check()`        | `wrap_daily_financial_check()`             | `pages/1_Dashboard.py` <br> `pages/6_Alerts.py` | Wrapped function returns overview data and list of alerts. |
| `smart_recommendations()`        | `wrap_smart_recommendations()`             | `pages/6_Alerts.py` | CLI stub, wrapped to return "under development" message. |
| `spending_alerts_system()`       | `wrap_spending_alerts_system()`            | `pages/6_Alerts.py` | CLI stub, wrapped to return "under development" message. |
| `savings_opportunities()`        | `wrap_savings_opportunities()`             | `pages/6_Alerts.py` | CLI stub, wrapped to return "under development" message. |
| `set_financial_goals()`          | `wrap_set_financial_goals()`               | `pages/6_Alerts.py` | CLI stub, wrapped to return "under development" message. |
| `track_financial_goals()`        | `wrap_track_financial_goals()`             | `pages/6_Alerts.py` | CLI stub, wrapped to return "under development" message. |
| `smart_assistant_menu()`         | N/A (CLI menu loop)                        | `app.py` (Sidebar Navigation) | Replaced by Streamlit's multi-page navigation. |

---

## `features/data_management/data.py` (CLI Original)

| CLI Function (`data.py`)         | Streamlit Wrapper (`cli_logic_wrapper.py`) | Streamlit Page/Component | Notes |
| :------------------------------- | :----------------------------------------- | :----------------------- | :---- |
| `export_transactions()`          | `wrap_export_transactions()`               | `pages/7_Settings.py` | Wrapped function takes format as parameter and returns file content/metadata. |
| `export_monthly_report()`        | `wrap_export_monthly_report()`             | `pages/7_Settings.py` | CLI stub, wrapped to return "under development" message. |
| `import_transactions()`          | `wrap_import_transactions()`               | `pages/7_Settings.py` | CLI stub, wrapped to return "under development" message (with detailed conflict report in `cli_logic_wrapper.py`). |
| `backup_data()`                  | `wrap_backup_data()`                       | `pages/7_Settings.py` | CLI stub, wrapped to return "under development" message. |
| `restore_data()`                 | `wrap_restore_data()`                      | `pages/7_Settings.py` | CLI stub, wrapped to return "under development" message. |
| `validate_data()`                | `wrap_validate_data()`                     | `pages/7_Settings.py` | CLI stub, wrapped to return "under development" message. |
| `data_management_menu()`         | N/A (CLI menu loop)                        | `app.py` (Sidebar Navigation) | Replaced by Streamlit's multi-page navigation. |

---

## `main.py` (CLI Original)

**Description:** Main CLI entry point, menu handling, and dispatch.
**Mapped to Streamlit:** `app.py` (main entry for Streamlit), `app.py` (Sidebar Navigation). CLI logic for `subprocess.run(["streamlit", "run", ...])` is removed as this *is* the Streamlit app.

---

## New Streamlit-Specific Components/Helpers

| Streamlit File/Function               | Purpose                                      | Notes |
| :------------------------------------ | :------------------------------------------- | :---- |
| `streamlit_app/utils/calculations.py` | Extracts and centralizes calculation logic. | Calls functions from `cli_logic_wrapper.py` for raw data. |
| `get_financial_summary()`             | Dashboard/Analytics summary                  | Extracts logic from `list_transactions`. |
| `get_budget_summary_for_month()`      | Budget page summary                          | Extracts logic from `view_budgets`. |
| `get_transactions_dataframe()`        | Analytics/Display helper                     | Converts raw transaction list to DataFrame. |
| `get_monthly_spending_by_category_for_analytics()` | Analytics helper                     | Uses `wrap_load_monthly_transactions`. |
| `get_monthly_income_by_source_for_analytics()` | Analytics helper                     | Uses `data_manager.load_transactions`. |
| `get_total_balance()`                 | Dashboard/Analytics total balance            | Uses `get_financial_summary`. |
| `streamlit_app/utils/helpers.py`      | UI formatting helpers                        | `from_paisa_for_display()`, `display_currency()`. |
| `streamlit_app/utils/data_manager.py` | Extended `data_manager` for CRUD             | Adds `delete_transaction_by_id()`, `update_transaction()` for Streamlit UI. |
