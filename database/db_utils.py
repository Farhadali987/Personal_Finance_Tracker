# This file is DEPRECATED.
# All data handling has been migrated to use finance_tracker/utils/data_manager.py
# Do not use functions from this file.

from datetime import datetime

TRANSACTIONS_FILE = "database/transactions.txt"
BUDGETS_FILE = "database/budgets.txt"

def load_transactions():
    """Loads all transactions from the transactions.txt file."""
    transactions = []
    try:
        with open(TRANSACTIONS_FILE, "r") as f:
            for line in f:
                line = line.strip()
                if line:
                    parts = line.split(",")
                    if len(parts) == 5:
                        transactions.append({
                            "date": parts[0],
                            "type": parts[1],
                            "category": parts[2],
                            "amount_paisa": int(parts[3]),
                            "description": parts[4]
                        })
    except FileNotFoundError:
        pass  # Return empty list if file doesn't exist
    return transactions

def add_transaction_to_file(date, transaction_type, category, amount_paisa, description):
    """Appends a single transaction to the transactions.txt file."""
    with open(TRANSACTIONS_FILE, "a") as f:
        f.write(f"{date},{transaction_type},{category},{amount_paisa},{description}\n")

def load_budgets():
    """Loads all budgets from the budgets.txt file into a dictionary."""
    budgets = {}
    try:
        with open(BUDGETS_FILE, "r") as f:
            for line in f:
                line = line.strip()
                if line:
                    category, amount_paisa = line.split(",")
                    budgets[category] = int(amount_paisa)
    except FileNotFoundError:
        pass  # Return empty dict if file doesn't exist
    return budgets

def save_budgets(budgets):
    """Saves the budgets dictionary to the budgets.txt file."""
    with open(BUDGETS_FILE, "w") as f:
        for category, amount_paisa in budgets.items():
            f.write(f"{category},{amount_paisa}\n")

