import os
import csv
import uuid
from datetime import datetime

# Import the new data manager
from finance_tracker.utils import data_manager

# Define old data file paths
OLD_DATA_DIR = "database"
OLD_TRANSACTIONS_FILE = os.path.join(OLD_DATA_DIR, "transactions.txt")
OLD_BUDGETS_FILE = os.path.join(OLD_DATA_DIR, "budgets.txt")

def migrate_transactions():
    """Reads transactions from old .txt file, converts to new format, and saves using data_manager."""
    if not os.path.exists(OLD_TRANSACTIONS_FILE):
        print(f"No old transactions file found at {OLD_TRANSACTIONS_FILE}. Skipping transaction migration.")
        return

    print(f"Migrating transactions from {OLD_TRANSACTIONS_FILE}...")
    new_transactions = data_manager.load_transactions() # Load existing new transactions to append to

    with open(OLD_TRANSACTIONS_FILE, "r", encoding="utf-8") as f:
        reader = csv.reader(f)
        for i, row in enumerate(reader):
            if len(row) == 5:
                try:
                    # Add a unique ID and ensure amount is integer (paisa)
                    transaction = {
                        "id": str(uuid.uuid4()), # Generate a unique ID
                        "date": row[0],
                        "type": row[1],
                        "category": row[2],
                        "amount_paisa": int(row[3]),
                        "description": row[4]
                    }
                    new_transactions.append(transaction)
                except ValueError:
                    print(f"Warning: Skipping malformed transaction row {i+1}: {row}")
            else:
                print(f"Warning: Skipping malformed transaction row {i+1}: {row}")
    
    data_manager.save_transactions(new_transactions)
    print(f"Transaction migration complete. {len(new_transactions)} transactions saved.")

def migrate_budgets():
    """Reads budgets from old .txt file, converts to new format, and saves using data_manager."""
    if not os.path.exists(OLD_BUDGETS_FILE):
        print(f"No old budgets file found at {OLD_BUDGETS_FILE}. Skipping budget migration.")
        return

    print(f"Migrating budgets from {OLD_BUDGETS_FILE}...")
    new_budgets = data_manager.load_budgets() # Load existing new budgets to update

    with open(OLD_BUDGETS_FILE, "r", encoding="utf-8") as f:
        reader = csv.reader(f)
        for i, row in enumerate(reader):
            if len(row) == 2:
                try:
                    category = row[0]
                    amount_paisa = int(row[1])
                    new_budgets[category] = amount_paisa # Budgets are stored as a dict with category as key
                except ValueError:
                    print(f"Warning: Skipping malformed budget row {i+1}: {row}")
            else:
                print(f"Warning: Skipping malformed budget row {i+1}: {row}")
    
    data_manager.save_budgets(new_budgets)
    print(f"Budget migration complete. {len(new_budgets)} budget entries saved.")

def main():
    print("Starting data migration...")
    os.makedirs("scripts", exist_ok=True) # Ensure scripts directory exists
    migrate_transactions()
    migrate_budgets()
    print("Data migration process finished.")

if __name__ == "__main__":
    main()
