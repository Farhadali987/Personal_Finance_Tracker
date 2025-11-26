import os
from datetime import datetime

DATA_DIR = "database"
TRANSACTIONS_FILE = os.path.join(DATA_DIR, "transactions.txt")
BUDGETS_FILE = os.path.join(DATA_DIR, "budgets.txt")

# Ensure data directory exists
os.makedirs(DATA_DIR, exist_ok=True)

def load_transactions():
    """Loads transactions from transactions.txt."""
    transactions = _load_txt(TRANSACTIONS_FILE, [], "transactions")
    return transactions

def save_transactions(transactions):
    """Saves transactions to transactions.txt."""
    _save_txt(TRANSACTIONS_FILE, transactions, "transactions")

def load_budgets():
    """Loads budgets from budgets.txt."""
    budgets = _load_txt(BUDGETS_FILE, {}, "budgets")
    return budgets

def save_budgets(budgets):
    """Saves budgets to budgets.txt."""
    _save_txt(BUDGETS_FILE, budgets, "budgets")

def add_transaction(transaction_data):
    """Adds a new transaction to the transactions.json file."""
    transactions = load_transactions()
    transactions.append(transaction_data)
    save_transactions(transactions)

def get_transaction_categories(type="all"):
    """Returns a list of predefined transaction categories."""
    expense_categories = ["Food", "Transport", "Shopping", "Bills", "Entertainment", "Health", "Other Expense"]
    income_categories = ["Salary", "Freelance", "Business", "Investment", "Gift", "Other Income"]
    
    if type == "expense":
        return expense_categories
    elif type == "income":
        return income_categories
    else:
        return expense_categories + income_categories