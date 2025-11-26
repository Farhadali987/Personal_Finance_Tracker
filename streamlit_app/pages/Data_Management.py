import streamlit as st
import pandas as pd
from datetime import datetime
import os
import sys
import zipfile

sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))
from utils import data_manager

BACKUP_DIR = "backups"

def app():
    st.title("🗃️ Data Management")

    st.markdown("---")

    # --- Export Transactions ---
    st.header("Export Data")
    
    export_option = st.selectbox("Select data to export", ["Transactions (CSV)", "Budgets (CSV)"])

    if st.button("Generate Export File"):
        if export_option == "Transactions (CSV)":
            transactions = data_manager.load_transactions()
            if transactions:
                df = pd.DataFrame(transactions)
                csv = df.to_csv(index=False).encode('utf-8')
                st.download_button(
                    label="Download Transactions CSV",
                    data=csv,
                    file_name="transactions_export.csv",
                    mime="text/csv"
                )
            else:
                st.info("No transactions to export.")
        elif export_option == "Budgets (CSV)":
            budgets = data_manager.load_budgets()
            if budgets:
                df = pd.DataFrame(list(budgets.items()), columns=['Category', 'Amount_Paisa'])
                df['Amount'] = df['Amount_Paisa'] / 100 # Convert to Rs for display in export
                csv = df[['Category', 'Amount']].to_csv(index=False).encode('utf-8')
                st.download_button(
                    label="Download Budgets CSV",
                    data=csv,
                    file_name="budgets_export.csv",
                    mime="text/csv"
                )
            else:
                st.info("No budgets to export.")

    st.markdown("---")

    # --- Import Transactions ---
    st.header("Import Transactions (CSV)")
    
    uploaded_file = st.file_uploader("Upload CSV file", type=["csv"])

    if uploaded_file is not None:
        try:
            df_import = pd.read_csv(uploaded_file)
            st.write("Preview of uploaded data:")
            st.dataframe(df_import)

            if st.button("Confirm and Import Transactions"):
                # Basic validation: check for expected columns
                required_cols = ["date", "type", "category", "amount", "description"]
                if not all(col in df_import.columns for col in required_cols):
                    st.error(f"CSV must contain the following columns: {', '.join(required_cols)}")
                else:
                    new_transactions_count = 0
                    for index, row in df_import.iterrows():
                        # Basic type/amount validation
                        if not isinstance(row['amount'], (int, float)) or row['amount'] <= 0:
                            st.warning(f"Skipping row {index+1}: Invalid amount '{row['amount']}'.")
                            continue
                        if row['type'].lower() not in ['expense', 'income']:
                            st.warning(f"Skipping row {index+1}: Invalid transaction type '{row['type']}'. Must be 'expense' or 'income'.")
                            continue
                        
                        transaction_data = {
                            "date": str(row['date']), # Ensure date is string
                            "type": str(row['type']).lower(),
                            "category": str(row['category']),
                            "amount": int(float(row['amount']) * 100), # Convert to paisa
                            "description": str(row['description'])
                        }
                        data_manager.add_transaction(transaction_data)
                        new_transactions_count += 1
                    st.success(f"Successfully imported {new_transactions_count} transactions!")
                    if new_transactions_count < len(df_import):
                        st.warning(f"{len(df_import) - new_transactions_count} rows were skipped due to validation errors.")

        except Exception as e:
            st.error(f"Error processing file: {e}")

    st.markdown("---")

    # --- Backup System ---
    st.header("Backup and Restore")

    # Ensure backup directory exists
    os.makedirs(BACKUP_DIR, exist_ok=True)

    if st.button("Create Backup"):
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        backup_filename = os.path.join(BACKUP_DIR, f"finance_tracker_backup_{timestamp}.zip")
        
        with zipfile.ZipFile(backup_filename, 'w') as zipf:
            # Add transactions.txt
            if os.path.exists(data_manager.TRANSACTIONS_FILE):
                zipf.write(data_manager.TRANSACTIONS_FILE, os.path.basename(data_manager.TRANSACTIONS_FILE))
            # Add budgets.txt
            if os.path.exists(data_manager.BUDGETS_FILE):
                zipf.write(data_manager.BUDGETS_FILE, os.path.basename(data_manager.BUDGETS_FILE))
        
        st.success(f"Backup created successfully: {backup_filename}")
        st.download_button(
            label="Download Backup Zip",
            data=open(backup_filename, "rb").read(),
            file_name=os.path.basename(backup_filename),
            mime="application/zip"
        )
    
    st.subheader("Restore from Backup")
    backup_files = [f for f in os.listdir(BACKUP_DIR) if f.endswith(".zip")]
    if backup_files:
        selected_backup = st.selectbox("Select a backup to restore", sorted(backup_files, reverse=True))
        if st.button("Restore Selected Backup"):
            backup_path = os.path.join(BACKUP_DIR, selected_backup)
            try:
                with zipfile.ZipFile(backup_path, 'r') as zipf:
                    # Extract transactions.txt
                    if os.path.basename(data_manager.TRANSACTIONS_FILE) in zipf.namelist():
                        zipf.extract(os.path.basename(data_manager.TRANSACTIONS_FILE), path=data_manager.DATA_DIR)
                    # Extract budgets.txt
                    if os.path.basename(data_manager.BUDGETS_FILE) in zipf.namelist():
                        zipf.extract(os.path.basename(data_manager.BUDGETS_FILE), path=data_manager.DATA_DIR)
                st.success(f"Data restored from {selected_backup} successfully!")
                st.info("Please refresh the page to see the restored data reflected in other sections.")
            except Exception as e:
                st.error(f"Error restoring backup: {e}")
    else:
        st.info("No backups found.")


if __name__ == "__main__":
    app()
