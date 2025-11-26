import os
from datetime import datetime

DATA_DIR = "database"
TRANSACTIONS_FILE = os.path.join(DATA_DIR, "transactions.txt")
BUDGETS_FILE = os.path.join(DATA_DIR, "budgets.txt")

# Ensure data directory exists
os.makedirs(DATA_DIR, exist_ok=True)

def _load_txt(filepath, default_value, type_of_data):
    """Loads data from a plain text file, or returns a default value if the file is not found."""
    if not os.path.exists(filepath):
        return default_value
    
    data = []
    with open(filepath, 'r', encoding='utf-8') as f:
        for line in f:
            line = line.strip()
            if line:
                parts = line.split(",")
                if type_of_data == "transactions" and len(parts) == 5:
                    data.append({
                        "date": parts[0],
                        "type": parts[1],
                        "category": parts[2],
                        "amount": int(parts[3]),
                        "description": parts[4]
                    })
                elif type_of_data == "budgets" and len(parts) == 2:
                    data.append({"category": parts[0], "amount": int(parts[1])})
    
    if type_of_data == "budgets":
        budgets_dict = {}
        for item in data:
            budgets_dict[item["category"]] = item["amount"]
        return budgets_dict
    return data

def _save_txt(filepath, data, type_of_data):
    """Saves data to a plain text file."""
    with open(filepath, 'w', encoding='utf-8') as f:
        if type_of_data == "transactions":
            for t in data:
                f.write(f"{t['date']},{t['type']},{t['category']},{t['amount']},{t['description']}\n")
        elif type_of_data == "budgets":
            for category, amount in data.items():
                f.write(f"{category},{amount}\n")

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
    """Adds a new transaction to the transactions.txt file."""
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
