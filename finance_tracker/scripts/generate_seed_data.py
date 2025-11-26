import json
import os
from datetime import datetime, timedelta
import uuid
import random

# Define paths
DATA_DIR = "finance_tracker/data"
TRANSACTIONS_FILE = os.path.join(DATA_DIR, "transactions.json")
BUDGETS_FILE = os.path.join(DATA_DIR, "budgets.json")
SETTINGS_FILE = os.path.join(DATA_DIR, "settings.json")

def generate_transactions(num_transactions=20):
    transactions = []
    
    expense_categories = ["Food", "Transport", "Shopping", "Bills", "Entertainment", "Health", "Other"]
    income_categories = ["Salary", "Freelance", "Business", "Investment", "Gift", "Other"]
    
    start_date = datetime.now() - timedelta(days=90) # Last 3 months
    
    for _ in range(num_transactions):
        date = (start_date + timedelta(days=random.randint(0, 89))).strftime("%Y-%m-%d")
        
        # Randomly choose between expense and income
        if random.random() < 0.7: # 70% chance of being an expense
            transaction_type = "expense"
            category = random.choice(expense_categories)
            amount_paisa = random.randint(500, 100000) # 5.00 to 1000.00
            description = f"Paid for {category.lower()} item"
        else:
            transaction_type = "income"
            category = random.choice(income_categories)
            amount_paisa = random.randint(100000, 5000000) # 1000.00 to 50000.00
            description = f"{category} received"
            
        transactions.append({
            "id": str(uuid.uuid4()),
            "date": date,
            "type": transaction_type,
            "category": category,
            "amount_paisa": amount_paisa,
            "description": description
        })
    return transactions

def generate_budgets():
    budgets = {}
    expense_categories = ["Food", "Transport", "Shopping", "Bills", "Entertainment", "Health"] # Exclude "Other" for specific budgets
    
    for category in expense_categories:
        budgets[category] = random.randint(100000, 500000) # 1000.00 to 5000.00
    return budgets

def generate_settings():
    return {
        "currency": "PKR",
        "date_format": "%Y-%m-%d"
    }

def save_json_data(data, file_path):
    os.makedirs(os.path.dirname(file_path), exist_ok=True)
    with open(file_path, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=4)
    print(f"Generated and saved data to {file_path}")

def main():
    print("Generating seed data...")
    
    transactions = generate_transactions(20)
    save_json_data(transactions, TRANSACTIONS_FILE)
    
    budgets = generate_budgets()
    save_json_data(budgets, BUDGETS_FILE)
    
    settings = generate_settings()
    save_json_data(settings, SETTINGS_FILE)
    
    print("Seed data generation complete.")

if __name__ == "__main__":
    main()
