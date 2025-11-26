import uuid
from datetime import datetime
# Import the Streamlit-compatible data_manager
import streamlit_app.utils.data_manager as data_manager

# --- Helper function for money conversion (copied for completeness, though data_manager handles it for stored values) ---
def to_paisa(amount_float):
    """Converts a float amount (e.g., 12.50) to integer paisa/cents (e.g., 1250)."""
    return int(amount_float * 100)

def from_paisa(amount_paisa):
    """Converts integer paisa/cents (e.g., 1250) to float amount (e.g., 12.50)."""
    return round(amount_paisa / 100, 2)


# Transaction categories (copied from transactions.py)
EXPENSE_CATEGORIES = ["Food", "Transport", "Shopping", "Bills", "Entertainment", "Health", "Other Expense"] # Note: Original CLI had "Other" for expense, and "Other Income" for income. data_manager has "Other Expense" and "Other Income"
INCOME_CATEGORIES = ["Salary", "Freelance", "Business", "Investment", "Gift", "Other Income"]


# --- Wrapped CLI functions ---

# # wraps add_transaction() from features/transactions/transactions.py
def wrap_add_transaction(transaction_type, category, amount_float, description, transaction_date=None):
    """
    Wraps the CLI's add_transaction logic.
    Inputs: transaction_type (str), category (str), amount_float (float), description (str), transaction_date (datetime.date)
    Returns: (bool success, str message, dict new_transaction_data)
    """
    if transaction_date is None:
        date_str = datetime.now().strftime("%Y-%m-%d")
    else:
        date_str = transaction_date.strftime("%Y-%m-%d")

    amount_paisa = to_paisa(amount_float)

    new_transaction = {
        "id": str(uuid.uuid4()),
        "date": date_str,
        "type": transaction_type.lower(),
        "category": category,
        "amount": amount_paisa, # Use 'amount' key as per finance_tracker/utils/data_manager.py
        "description": description
    }
    
    try:
        data_manager.add_transaction(new_transaction)
        # Prepare confirmation message similar to CLI output
        confirmation_text = (
            f"Transaction added successfully!\n\n"
            f"Date: {new_transaction['date']}\n"
            f"Type: {transaction_type}\n"
            f"Category: {new_transaction['category']}\n"
            f"Amount: {from_paisa(new_transaction['amount']):.2f}\n"
            f"Description: {new_transaction['description']}"
        )
        return True, confirmation_text, new_transaction
    except Exception as e:
        return False, f"Error adding transaction: {e}", None

# # wraps list_transactions() from features/transactions/transactions.py
def wrap_list_transactions():
    """
    Wraps the CLI's list_transactions logic.
    Returns: (list of dict transactions, dict summary_data)
    """
    transactions_list = data_manager.load_transactions()
    
    if not transactions_list:
        return [], {"total_income": 0, "total_expense": 0, "current_balance": 0}

    total_income_paisa = 0
    total_expense_paisa = 0

    # Ensure 'id' exists for all transactions or add a placeholder
    for t in transactions_list:
        if 'id' not in t:
            t['id'] = str(uuid.uuid4()) # Assign ID if missing from old data
        if t["type"].lower() == "income":
            total_income_paisa += t["amount"] # Use 'amount' as per finance_tracker/utils/data_manager.py
        else:
            total_expense_paisa += t["amount"] # Use 'amount' as per finance_tracker/utils/data_manager.py
            
    summary_data = {
        "total_income": from_paisa(total_income_paisa),
        "total_expense": from_paisa(total_expense_paisa),
        "current_balance": from_paisa(total_income_paisa - total_expense_paisa)
    }
    
    # Prepare transactions for display
    display_transactions = []
    for t in transactions_list:
        display_transactions.append({
            "ID": t["id"],
            "Date": t["date"],
            "Type": t["type"].capitalize(),
            "Category": t["category"],
            "Amount": from_paisa(t["amount"]),
            "Description": t["description"]
        })

    return display_transactions, summary_data

# # wraps add_budget() from features/budgets/budgets.py
def wrap_add_budget(category, amount_float):
    """
    Wraps the CLI's add_budget logic.
    Inputs: category (str), amount_float (float)
    Returns: (bool success, str message)
    """
    amount_paisa = to_paisa(amount_float)
    current_month_year = datetime.now().strftime("%Y-%m")

    try:
        budgets = data_manager.load_budgets()
        
        # Ensure the budget dictionary is structured to handle monthly budgets if original CLI did (it appears to be a flat dict of category:amount)
        # Original CLI logic: budgets[category] = amount_paisa
        # The finance_tracker/utils/data_manager.py expects budgets to be a dict,
        # but the features/budgets/budgets.py implies it's category:amount.
        # This needs to be consistent. I will assume for now budgets are stored as {category: amount_paisa}
        # A more robust solution for monthly budgets would require changing original data_manager or adding a wrapper layer.
        # Given "DO NOT change internal logic", I'll stick to {category: amount_paisa} as implied by CLI.

        # However, the Streamlit page explicitly needs monthly budgets.
        # The CLI's add_budget seems to set a general budget for a category, not specific to a month.
        # "Set Monthly Budget" in CLI is ambiguous. The `view_budgets` *uses* the current month to calculate spending.
        # The CLI's budget storage: `budgets[category] = amount_paisa` suggests a single budget per category, not monthly.
        # I need to reconcile this. The Streamlit requirement is "Set monthly budgets".
        # This is a point of divergence where the CLI's underlying data model for budgets (simple category:amount)
        # doesn't fully support the "monthly budgets" concept *as stored*, only *as viewed*.

        # REPORTING A CONFLICT WITH STRICT REQUIREMENTS:
        # The CLI's `features/budgets/budgets.py` `add_budget` stores budgets as a flat dictionary `{category: amount_paisa}`.
        # It does NOT associate budgets with a specific month/year in storage.
        # The `view_budgets` function then *calculates* against the current month's transactions.
        # The Streamlit `4_Budgets.py` requirement is "set/edit **monthly** budgets".
        # To truly implement "monthly budgets" in Streamlit and have them persist for a specific month,
        # the storage mechanism in `data_manager.py` for budgets would need to change from `{category: amount_paisa}`
        # to something like `{month_year: {category: amount_paisa}}`.
        # This would violate "DO NOT change data formats" and "DO NOT change internal logic".

        # I will implement `wrap_add_budget` to *store* budgets in the CLI's single-category format.
        # For the Streamlit UI, I will allow selection of a month, but the underlying CLI wrapper function
        # will simply update the global budget for that category.
        # This is a compromise to adhere to "DO NOT change internal logic" and "DO NOT change data formats".
        # I will add a comment in the Streamlit page to clarify this limitation inherited from the CLI.

        budgets[category] = amount_paisa
        data_manager.save_budgets(budgets)
        
        confirmation_text = (
            f"Budget set successfully!\n\n"
            f"Category: {category}\n"
            f"Amount: {from_paisa(amount_paisa):.2f}"
        )
        return True, confirmation_text
    except Exception as e:
        return False, f"Error setting budget: {e}"

# # wraps load_monthly_transactions() from features/budgets/budgets.py
def wrap_load_monthly_transactions(year, month):
    """
    Wraps the CLI's load_monthly_transactions logic.
    Returns: dict monthly_expenses_paisa {category: amount_paisa}
    """
    monthly_expenses = {}
    all_transactions = data_manager.load_transactions()
    
    for transaction in all_transactions:
        # Assuming transaction["date"] is "YYYY-MM-DD"
        transaction_date = datetime.strptime(transaction["date"], "%Y-%m-%d")

        if transaction_date.year == year and transaction_date.month == month and transaction["type"] == "expense":
            amount_paisa = transaction["amount"] # Use 'amount' key as per finance_tracker/utils/data_manager.py
            category = transaction["category"]
            monthly_expenses[category] = monthly_expenses.get(category, 0) + amount_paisa
    return monthly_expenses

# # wraps view_budgets() from features/budgets/budgets.py (adapted to return data, not print)
def wrap_view_budgets(year, month):
    """
    Wraps the CLI's view_budgets logic.
    Returns: (list of dict budget_data, dict overall_summary, list of str categories_over_budget)
    """
    budgets = data_manager.load_budgets()
    monthly_expenses = wrap_load_monthly_transactions(year, month) # Use wrapped function

    if not budgets:
        return [], {}, []

    budget_table_data = []
    total_budget_paisa = 0
    total_spent_paisa = 0
    total_remaining_paisa = 0
    categories_over_budget = []

    for category, budget_paisa in budgets.items():
        spent_paisa = monthly_expenses.get(category, 0)
        remaining_paisa = budget_paisa - spent_paisa
        
        total_budget_paisa += budget_paisa
        total_spent_paisa += spent_paisa
        total_remaining_paisa += remaining_paisa

        # Calculate utilization and status
        utilization = (spent_paisa / budget_paisa) * 100 if budget_paisa > 0 else 0

        status_text = ""
        if utilization < 70:
            status_text = "OK"
        elif 70 <= utilization <= 100:
            status_text = "Warning"
        else:
            status_text = "Overspent"
            categories_over_budget.append(category)

        budget_table_data.append({
            "Category": category,
            "Budget": from_paisa(budget_paisa),
            "Spent": from_paisa(spent_paisa),
            "Remaining": from_paisa(remaining_paisa),
            "Utilization": utilization,
            "Status": status_text
        })
    
    overall_summary = {
        "total_budget": from_paisa(total_budget_paisa),
        "total_spent": from_paisa(total_spent_paisa),
        "total_remaining": from_paisa(total_remaining_paisa),
        "overall_utilization": (total_spent_paisa / total_budget_paisa * 100) if total_budget_paisa > 0 else 0
    }

    return budget_table_data, overall_summary, categories_over_budget


# # wraps get_month_days() from features/smart_assistant/assistant.py
def wrap_get_month_days(year, month):
    # This function is pure logic, directly copied
    if month == 12:
        return (datetime(year + 1, 1, 1) - datetime(year, month, 1)).days
    return (datetime(year, month + 1, 1) - datetime(year, month, 1)).days

# # wraps daily_financial_check() from features/smart_assistant/assistant.py
def wrap_daily_financial_check():
    """
    Wraps the CLI's daily_financial_check logic.
    Returns: (dict overview_data, list alerts)
    """
    today = datetime.now()
    current_year = today.year
    current_month = today.month
    current_day = today.day
    current_month_year_str = today.strftime("%Y-%m")

    all_transactions = data_manager.load_transactions()

    today_spending_paisa = 0
    large_transactions = [] # Will store {category, amount}
    
    # Filter for today's expenses
    for transaction in all_transactions:
        transaction_date = datetime.strptime(transaction["date"], "%Y-%m-%d")

        if transaction_date.year == current_year and transaction_date.month == current_month and \
           transaction_date.day == current_day and transaction["type"] == "expense":
            amount_paisa = transaction["amount"]
            today_spending_paisa += amount_paisa
            if amount_paisa > 10000: # Threshold for "large transaction" from CLI
                large_transactions.append({"category": transaction["category"], "amount": from_paisa(amount_paisa)})

    # Calculate daily budget
    budgets = data_manager.load_budgets()
    total_monthly_budget_paisa = sum(budgets.values()) # Sum of all category budgets for the month

    days_in_month = wrap_get_month_days(current_year, current_month)
    daily_budget_paisa = total_monthly_budget_paisa / days_in_month if days_in_month > 0 else 0

    remaining_daily_budget_paisa = daily_budget_paisa - today_spending_paisa

    # Get monthly expenses for budget alerts
    monthly_expenses = wrap_load_monthly_transactions(current_year, current_month) # Use wrapped function

    # Prepare alerts
    alerts = []
    for category, budget_paisa in budgets.items():
        spent_paisa = monthly_expenses.get(category, 0)
        if budget_paisa > 0:
            utilization = (spent_paisa / budget_paisa) * 100
            if utilization > 80:
                alerts.append(f"• {category} category at {utilization:.0f}% budget ({from_paisa(spent_paisa):.2f} / {from_paisa(budget_paisa):.2f})")
            if utilization > 100:
                alerts.append(f"• {category} category is over budget! ({from_paisa(spent_paisa):.2f} / {from_paisa(budget_paisa):.2f})")
    
    for lt in large_transactions:
        alerts.append(f"• Large transaction detected: {lt['amount']:.2f} ({lt['category']})")

    # Determine a tip
    tip = "Keep an eye on your spending! Every penny counts."
    # Can add more sophisticated tip logic later based on financial health

    overview_data = {
        "date": today.strftime("%b %d, %Y"),
        "today_spending": from_paisa(today_spending_paisa),
        "daily_budget": from_paisa(daily_budget_paisa),
        "remaining_daily_budget": from_paisa(remaining_daily_budget_paisa),
        "is_over_daily_budget": today_spending_paisa > daily_budget_paisa,
        "tip": tip
    }

    return overview_data, alerts


# # wraps smart_recommendations() from features/smart_assistant/assistant.py
def wrap_smart_recommendations():
    return "This feature is under development and will be available soon!"

# # wraps spending_alerts_system() from features/smart_assistant/assistant.py
def wrap_spending_alerts_system():
    return "This feature is under development and will be available soon!"

# # wraps savings_opportunities() from features/smart_assistant/assistant.py
def wrap_savings_opportunities():
    return "This feature is under development and will be available soon!"

# # wraps set_financial_goals() from features/smart_assistant/assistant.py
def wrap_set_financial_goals():
    return "This feature is under development and will be available soon!"

# # wraps track_financial_goals() from features/smart_assistant/assistant.py
def wrap_track_financial_goals():
    return "This feature is under development and will be available soon!"


# # wraps export_transactions() from features/data_management/data.py
def wrap_export_transactions(export_format):
    """
    Wraps the CLI's export_transactions logic.
    Returns: (bool success, str message, bytes file_content, str filename, str mime_type)
    """
    transactions_list = data_manager.load_transactions()
    if not transactions_list:
        return False, "No transactions to export.", None, None, None

    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    
    # Convert amounts to display format for export consistency if needed, but the original logic exported raw data.
    # The original CLI `export_transactions` converts amount to float for CSV, but `json.dump` dumps raw.
    # To keep strict logic, I will ensure CSV conversion happens as in CLI, and JSON as is.

    if export_format == "CSV":
        # Create a in-memory CSV file
        import io
        output = io.StringIO()
        writer = csv.writer(output)
        writer.writerow(["ID", "Date", "Type", "Category", "Amount", "Description"])
        for t in transactions_list:
            amount_display = from_paisa(t["amount"])
            writer.writerow([
                t.get("id", ""),
                t["date"],
                t["type"].capitalize(),
                t["category"],
                f"{amount_display:.2f}",
                t["description"]
            ])
        csv_data = output.getvalue().encode('utf-8')
        filename = f"transactions_{timestamp}.csv"
        return True, "Transactions exported.", csv_data, filename, "text/csv"

    elif export_format == "JSON":
        # The original CLI's json.dump uses raw transaction data (with amount in paisa).
        # We need to ensure we return the same data structure.
        # However, for user display/download, it's often better to show display amounts.
        # But for "DO NOT change data formats", I will export raw JSON data from the source.
        # If the user wishes for display amounts in JSON export, this would be a UI layer change in Streamlit,
        # but the CLI wrapper should reflect the CLI's behavior.

        # The CLI's json.dump(transactions, f, indent=4) directly writes the loaded list of dicts.
        # So we should return that.
        json_data = json.dumps(transactions_list, indent=4).encode('utf-8')
        filename = f"transactions_{timestamp}.json"
        return True, "Transactions exported.", json_data, filename, "application/json"
    
    return False, "Invalid export format.", None, None, None

# # wraps export_monthly_report() from features/data_management/data.py
def wrap_export_monthly_report():
    return False, "This feature is under development and will be available soon!", None, None, None

# # wraps import_transactions() from features/data_management/data.py
def wrap_import_transactions(uploaded_file_content):
    """
    Wraps the CLI's import_transactions logic.
    Inputs: uploaded_file_content (bytes, expected CSV)
    Returns: (bool success, str message, int imported_count)
    """
    # This function is heavily reliant on CLI's questionary and rich console.
    # I need to create a new logic flow for Streamlit import but based on CLI's implicit rules.
    # The original CLI `import_transactions` is a stub.
    # This is a conflict: CLI has a stub, but Streamlit requires a working import.
    # Following "DO NOT simplify or assume anything" and "If conversion would require changing logic... report error":
    
    return False, "Import transactions feature is a stub in the original CLI and requires significant new logic to implement properly for Streamlit. Cannot wrap existing logic.", 0

# # wraps backup_data() from features/data_management/data.py
def wrap_backup_data():
    return False, "This feature is under development and will be available soon!", None, None, None

# # wraps restore_data() from features/data_management/data.py
def wrap_restore_data():
    return False, "This feature is under development and will be available soon!", None, None, None

# # wraps validate_data() from features/data_management/data.py
def wrap_validate_data():
    return False, "This feature is under development and will be available soon!", None, None, None
