import os
import json
from finance_tracker.utils.data_manager import TRANSACTIONS_FILE, save_transactions, load_transactions

def fix_transactions_json():
    print(f"Checking and fixing {TRANSACTIONS_FILE}...")
    
    transactions = load_transactions()
    needs_save = False
    
    fixed_transactions = []
    for t in transactions:
        # Fix: Ensure 'amount_paisa' key is present and convert 'amount' if necessary
        if "amount" in t and "amount_paisa" not in t:
            t["amount_paisa"] = t["amount"]
            del t["amount"]
            needs_save = True
        
        # Fix: Ensure 'type' is lowercase
        if "type" in t and t["type"].isupper() or t["type"][0].isupper():
            t["type"] = t["type"].lower()
            needs_save = True
        
        fixed_transactions.append(t)

    if needs_save:
        print(f"Applying fixes and saving corrected data to {TRANSACTIONS_FILE}...")
        save_transactions(fixed_transactions)
        print("Fixes applied successfully!")
    else:
        print("No fixes needed for transactions.json.")

if __name__ == "__main__":
    os.makedirs("scripts", exist_ok=True)
    fix_transactions_json()
