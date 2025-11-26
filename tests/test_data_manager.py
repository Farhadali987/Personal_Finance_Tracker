import pytest
import os
import json
import shutil # Added import
import finance_tracker.utils.data_manager as dm # Import as dm to easily monkeypatch

# Use a temporary directory for tests
@pytest.fixture(autouse=True)
def run_around_tests(tmpdir, monkeypatch): # Added monkeypatch
    # Monkeypatch the DATA_DIR and file paths to use the temporary directory
    # This ensures tests don't interfere with actual application data
    
    test_data_dir = str(tmpdir.mkdir("test_data"))
    
    monkeypatch.setattr(dm, 'DATA_DIR', test_data_dir)
    monkeypatch.setattr(dm, 'TRANSACTIONS_FILE', os.path.join(test_data_dir, "transactions.json"))
    monkeypatch.setattr(dm, 'BUDGETS_FILE', os.path.join(test_data_dir, "budgets.json"))
    monkeypatch.setattr(dm, 'SETTINGS_FILE', os.path.join(test_data_dir, "settings.json"))

    # Re-initialize default files for the test environment using the monkeypatched paths
    # Note: These calls should now use the monkeypatched file paths internally
    if not os.path.exists(dm.TRANSACTIONS_FILE):
        dm._save_json(dm.TRANSACTIONS_FILE, [])
    if not os.path.exists(dm.BUDGETS_FILE):
        dm._save_json(dm.BUDGETS_FILE, {})
    if not os.path.exists(dm.SETTINGS_FILE):
        dm._save_json(dm.SETTINGS_FILE, {"currency": "PKR", "date_format": "%Y-%m-%d"})

    yield # Run the test

    # Clean up the temporary directory
    shutil.rmtree(tmpdir, ignore_errors=True)

class TestDataManager:

    def test_load_empty_transactions(self):
        # Ensure the file doesn't exist initially
        if os.path.exists(dm.TRANSACTIONS_FILE):
            os.remove(dm.TRANSACTIONS_FILE)
        transactions = dm.load_transactions()
        assert transactions == []

    def test_save_and_load_transactions(self):
        test_transactions = [
            {"id": "1", "date": "2023-01-01", "type": "expense", "category": "Food", "amount_paisa": 10000, "description": "Lunch"},
            {"id": "2", "date": "2023-01-02", "type": "income", "category": "Salary", "amount_paisa": 500000, "description": "Monthly Salary"}
        ]
        dm.save_transactions(test_transactions)
        loaded_transactions = dm.load_transactions()
        assert loaded_transactions == test_transactions

    def test_load_empty_budgets(self):
        if os.path.exists(dm.BUDGETS_FILE):
            os.remove(dm.BUDGETS_FILE)
        budgets = dm.load_budgets()
        assert budgets == {}

    def test_save_and_load_budgets(self):
        test_budgets = {"Food": 50000, "Transport": 20000}
        dm.save_budgets(test_budgets)
        loaded_budgets = dm.load_budgets()
        assert loaded_budgets == test_budgets

    def test_load_default_settings(self):
        if os.path.exists(dm.SETTINGS_FILE):
            os.remove(dm.SETTINGS_FILE)
        settings = dm.load_settings()
        assert settings == {"currency": "PKR", "date_format": "%Y-%m-%d"}

    def test_save_and_load_settings(self):
        test_settings = {"currency": "USD", "date_format": "%m/%d/%Y"}
        dm.save_settings(test_settings)
        loaded_settings = dm.load_settings()
        assert loaded_settings == test_settings

    def test_file_locking_mechanism(self, tmpdir, monkeypatch): # Added monkeypatch
        # This test primarily checks if the lock file is created and removed
        # Concurrency testing is more complex and might require separate integration tests
        test_file = os.path.join(dm.DATA_DIR, "test_lock_file.json")
        lock_file = test_file + dm.LOCK_SUFFIX

        # Simulate saving to trigger lock
        dm._save_json(test_file, {"test": "data"})
        
        assert not os.path.exists(lock_file) # Lock file should be removed after _save_json completes
        
        # Manually create a lock file and try to save, it should time out and return False
        fd = os.open(lock_file, os.O_CREAT | os.O_EXCL | os.O_WRONLY)
        os.close(fd)
        
        # Temporarily reduce LOCK_TIMEOUT for faster test failure
        original_lock_timeout = dm.LOCK_TIMEOUT
        monkeypatch.setattr(dm, 'LOCK_TIMEOUT', 0.1) # Very short timeout for testing

        try:
            success = dm._save_json(test_file, {"another": "data"})
            assert not success # Should fail to acquire lock
        finally:
            monkeypatch.setattr(dm, 'LOCK_TIMEOUT', original_lock_timeout) # Restore original timeout
            if os.path.exists(lock_file):
                os.remove(lock_file)

        # Test loading while a lock file exists (should still load after warning)
        fd = os.open(lock_file, os.O_CREAT | os.O_EXCL | os.O_WRONLY)
        os.close(fd)
        
        # _load_json should log a warning but still attempt to load
        with pytest.warns(UserWarning, match="Lock file for .* present for too long"): # Updated warning pattern
            loaded_data = dm._load_json(test_file)
            assert loaded_data == {"test": "data"} # Should still load the original data

        if os.path.exists(lock_file):
            os.remove(lock_file)
