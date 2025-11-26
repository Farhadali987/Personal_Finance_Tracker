import questionary
import csv
import json
import os
import shutil
from datetime import datetime
from rich.console import Console
from rich.panel import Panel # Added import for Panel
from rich.text import Text # Added import for Text
from finance_tracker.utils import data_manager # Updated import

console = Console()
EXPORTS_DIR = "exports"
BACKUPS_DIR = "backups"

def export_transactions():
    """Exports all transactions to a file in the format of the user's choice."""
    if not os.path.exists(EXPORTS_DIR):
        os.makedirs(EXPORTS_DIR)

    export_format = questionary.select(
        "Choose the export format:",
        choices=["CSV", "JSON"]
    ).ask()

    if export_format is None: # User cancelled
        console.print("[red]Export cancelled.[/red]")
        return

    transactions = data_manager.load_transactions() # Updated to use data_manager
    if not transactions:
        console.print(Panel("[yellow]No transactions to export.[/yellow]", title="[bold yellow]Export Status[/bold yellow]", border_style="yellow"))
        return

    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    
    if export_format == "CSV":
        filename = os.path.join(EXPORTS_DIR, f"transactions_{timestamp}.csv")
        try:
            with open(filename, "w", newline="", encoding="utf-8") as f:
                writer = csv.writer(f)
                # Write header row - including 'ID' for completeness, though not strictly required by old format
                writer.writerow(["ID", "Date", "Type", "Category", "Amount", "Description"])
                for t in transactions:
                    amount = t["amount_paisa"] / 100
                    writer.writerow([
                        t.get("id", ""), # Include ID, gracefully handle if missing (though it shouldn't be now)
                        t["date"],
                        t["type"].capitalize(), # Capitalize for display consistency
                        t["category"],
                        f"{amount:.2f}",
                        t["description"]
                    ])
            console.print(Panel(
                f"[green]Transactions successfully exported to [bold]{filename}[/bold][/green]",
                title="[bold green]Export Complete[/bold green]",
                border_style="green"
            ))
        except IOError as e:
            console.print(f"[red]Error exporting to CSV: {e}[/red]")

    elif export_format == "JSON":
        filename = os.path.join(EXPORTS_DIR, f"transactions_{timestamp}.json")
        try:
            with open(filename, "w", encoding="utf-8") as f: # Ensure encoding
                json.dump(transactions, f, indent=4)
            console.print(Panel(
                f"[green]Transactions successfully exported to [bold]{filename}[/bold][/green]",
                title="[bold green]Export Complete[/bold green]",
                border_style="green"
            ))
        except IOError as e:
            console.print(f"[red]Error exporting to JSON: {e}[/red]")

def export_monthly_report():
    console.print(Panel("[yellow]This feature is under development and will be available soon![/yellow]", title="[bold yellow]Feature Coming Soon[/bold yellow]", border_style="yellow"))

def import_transactions():
    console.print(Panel("[yellow]This feature is under development and will be available soon![/yellow]", title="[bold yellow]Feature Coming Soon[/bold yellow]", border_style="yellow"))

def backup_data():
    console.print(Panel("[yellow]This feature is under development and will be available soon![/yellow]", title="[bold yellow]Feature Coming Soon[/bold yellow]", border_style="yellow"))

def restore_data():
    console.print(Panel("[yellow]This feature is under development and will be available soon![/yellow]", title="[bold yellow]Feature Coming Soon[/bold yellow]", border_style="yellow"))

def validate_data():
    console.print(Panel("[yellow]This feature is under development and will be available soon![/yellow]", title="[bold yellow]Feature Coming Soon[/bold yellow]", border_style="yellow"))


def data_management_menu():
    """Provides a sub-menu for data management features."""
    while True:
        choice = questionary.select(
            "Data Management:",
            choices=[
                "Export Transactions",
                "Export Monthly Report",
                "Import Transactions",
                "Backup Data",
                "Restore Data",
                "Validate Data",
                "Back to Main Menu",
            ],
        ).ask()

        if choice == "Export Transactions":
            export_transactions()
        elif choice == "Export Monthly Report":
            export_monthly_report()
        elif choice == "Import Transactions":
            import_transactions()
        elif choice == "Backup Data":
            backup_data()
        elif choice == "Restore Data":
            restore_data()
        elif choice == "Validate Data":
            validate_data()
        elif choice == "Back to Main Menu" or choice is None:
            break

if __name__ == "__main__":
    data_management_menu()
