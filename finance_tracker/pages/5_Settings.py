import streamlit as st
import pandas as pd
import json
from datetime import datetime
import os
import shutil
from finance_tracker.utils import data_manager, calculations

st.set_page_config(layout="wide")

def settings_page():
    st.title("⚙️ Data Management & Settings")

    # --- Export Data ---
    st.subheader("Export Data")
    transactions = data_manager.load_transactions()
    budgets = data_manager.load_budgets()

    if transactions:
        df_transactions = pd.DataFrame(transactions)
        df_transactions['amount_display'] = df_transactions['amount'].apply(lambda x: x / 100) # for display
        
        st.download_button(
            label="Download Transactions as CSV",
            data=df_transactions.to_csv(index=False).encode('utf-8'),
            file_name=f"transactions_{datetime.now().strftime('%Y%m%d')}.csv",
            mime="text/csv",
            key="download_csv"
        )
        st.download_button(
            label="Download Transactions as JSON",
            data=json.dumps(transactions, indent=4).encode('utf-8'),
            file_name=f"transactions_{datetime.now().strftime('%Y%m%d')}.json",
            mime="application/json",
            key="download_json"
        )
    else:
        st.info("No transactions to export.")

    st.markdown("---")

    # --- Import Transactions ---
    st.subheader("Import Transactions from CSV")
    uploaded_file = st.file_uploader("Upload CSV file", type=["csv"])

    if uploaded_file is not None:
        try:
            df_import = pd.read_csv(uploaded_file)
            st.write("Preview of uploaded data:")
            st.dataframe(df_import)

            # Basic validation: Check for required columns
            required_cols = ['id', 'type', 'amount', 'date']
            if not all(col in df_import.columns for col in required_cols):
                st.error(f"Missing required columns in CSV. Needed: {', '.join(required_cols)}")
            else:
                st.warning("Ensure the 'amount' column is in base units (e.g., paisa) or will be converted. IDs should be unique.")
                if st.button("Confirm and Import Transactions"):
                    existing_transactions = data_manager.load_transactions()
                    imported_count = 0
                    duplicate_count = 0
                    
                    for index, row in df_import.iterrows():
                        # Convert amount to integer (paisa) if it's not already
                        try:
                            row['amount'] = int(float(row['amount']) * 100)
                        except ValueError:
                            st.error(f"Invalid amount for transaction ID {row.get('id', 'N/A')}. Skipping row.")
                            continue

                        # Ensure required fields are not empty
                        if not all(pd.notna(row[col]) for col in required_cols):
                            st.error(f"Skipping row {index+1} due to missing data in required fields.")
                            continue

                        # Check for duplicates based on ID
                        if any(t['id'] == str(row['id']) for t in existing_transactions):
                            duplicate_count += 1
                            continue
                        
                        # Prepare new transaction data
                        new_transaction = {
                            "id": str(row['id']),
                            "type": str(row['type']).lower(),
                            "amount": int(row['amount']),
                            "category": str(row['category']) if pd.notna(row.get('category')) else None,
                            "source": str(row['source']) if pd.notna(row.get('source')) else None,
                            "description": str(row['description']) if pd.notna(row.get('description')) else None,
                            "date": str(row['date'])
                        }
                        existing_transactions.append(new_transaction)
                        imported_count += 1
                    
                    data_manager.save_transactions(existing_transactions)
                    st.success(f"Successfully imported {imported_count} new transactions. {duplicate_count} duplicates skipped.")
                    st.experimental_rerun()

        except Exception as e:
            st.error(f"Error reading CSV file: {e}")

    st.markdown("---")

    # --- Backup System ---
    st.subheader("Backup & Restore")
    BACKUP_DIR = "backups"
    os.makedirs(BACKUP_DIR, exist_ok=True)

    if st.button("Create New Backup"):
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        backup_filename = os.path.join(BACKUP_DIR, f"finance_tracker_backup_{timestamp}.zip")
        
        # Create a temporary directory to zip
        temp_dir = os.path.join(BACKUP_DIR, f"temp_backup_{timestamp}")
        os.makedirs(temp_dir, exist_ok=True)
        
        # Copy data files to temp dir
        shutil.copy(data_manager.TRANSACTIONS_FILE, temp_dir)
        shutil.copy(data_manager.BUDGETS_FILE, temp_dir)
        if os.path.exists(data_manager.SETTINGS_FILE):
             shutil.copy(data_manager.SETTINGS_FILE, temp_dir)

        # Create zip archive
        shutil.make_archive(os.path.join(BACKUP_DIR, f"finance_tracker_backup_{timestamp}"), 'zip', temp_dir)
        
        # Clean up temp dir
        shutil.rmtree(temp_dir)

        st.success(f"Backup created: {os.path.basename(backup_filename)}")
        st.experimental_rerun()

    st.markdown("##### Restore from Backup")
    backup_files = [f for f in os.listdir(BACKUP_DIR) if f.endswith(".zip")]
    if backup_files:
        selected_backup = st.selectbox("Select a backup to restore", sorted(backup_files, reverse=True))
        if st.button(f"Restore from {selected_backup}"):
            backup_path = os.path.join(BACKUP_DIR, selected_backup)
            
            # Create a temporary directory for extraction
            extract_dir = os.path.join(BACKUP_DIR, f"restore_temp_{datetime.now().strftime('%Y%m%d%H%M%S')}")
            os.makedirs(extract_dir, exist_ok=True)
            
            try:
                shutil.unpack_archive(backup_path, extract_dir)
                
                # Check if extracted files exist and copy them back to data directory
                extracted_transactions_path = os.path.join(extract_dir, os.path.basename(data_manager.TRANSACTIONS_FILE))
                extracted_budgets_path = os.path.join(extract_dir, os.path.basename(data_manager.BUDGETS_FILE))
                extracted_settings_path = os.path.join(extract_dir, os.path.basename(data_manager.SETTINGS_FILE))

                if os.path.exists(extracted_transactions_path):
                    shutil.copy(extracted_transactions_path, data_manager.TRANSACTIONS_FILE)
                if os.path.exists(extracted_budgets_path):
                    shutil.copy(extracted_budgets_path, data_manager.BUDGETS_FILE)
                if os.path.exists(extracted_settings_path):
                    shutil.copy(extracted_settings_path, data_manager.SETTINGS_FILE)
                
                st.success(f"Successfully restored data from {selected_backup}. Please refresh the app to see changes.")
                st.experimental_rerun()
            except Exception as e:
                st.error(f"Error restoring backup: {e}")
            finally:
                # Clean up temp extraction directory
                shutil.rmtree(extract_dir)
    else:
        st.info("No backups found.")

    st.markdown("---")
    
    # --- Data Validation (Placeholder) ---
    st.subheader("Data Validation")
    st.info("Data validation features (e.g., checking for corrupt entries, missing data, verifying calculations) can be implemented here.")
    if st.button("Run Data Integrity Check (Coming Soon)"):
        st.warning("This feature is not yet fully implemented. It will check for data inconsistencies.")
        # Future implementation might involve:
        # 1. Loading all data
        # 2. Iterating through transactions to ensure amounts are integers, dates are valid, etc.
        # 3. Cross-referencing budgets with spending to find discrepancies
        # 4. Reporting issues and suggesting fixes