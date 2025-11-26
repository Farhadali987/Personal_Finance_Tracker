import questionary
import subprocess
from rich.console import Console
from rich.panel import Panel # Added import for Panel
from rich.text import Text # Added import for Text
from features.transactions import transactions
from features.budgets import budgets
from features.smart_assistant import assistant
from features.data_management import data

console = Console()

def main():
    """Main function to run the Personal Finance Tracker CLI."""
    console.clear()
    console.rule("[bold green]Welcome to Personal Finance Tracker CLI[/bold green]")
    console.print(Text("Your intelligent financial companion.", justify="center", style="italic blue"))
    console.rule()

    while True:
        # Wrap the menu in a Rich Panel
        menu_content = questionary.select(
            "What do you want to do?",
            choices=[
                "Add Transaction",
                "List Transactions",
                "Manage Budgets",
                "Smart Assistant",
                "Data Management",
                "Launch Web Dashboard",
                "Exit",
            ],
        ).ask()

        # Check if the user cancelled the selection (e.g., pressed Ctrl+C)
        if menu_content is None:
            console.print("[bold red]Exiting Finance Tracker. Goodbye![/bold red]")
            break
            
        console.print(Panel(Text(menu_content, style="bold magenta"), title="Selected Action", border_style="green"))


        if menu_content == "Add Transaction":
            transactions.add_transaction()
        elif menu_content == "List Transactions":
            transactions.list_transactions()
        elif menu_content == "Manage Budgets":
            budgets.budget_menu()
        elif menu_content == "Smart Assistant":
            assistant.smart_assistant_menu()
        elif menu_content == "Data Management":
            data.data_management_menu()
        elif menu_content == "Launch Web Dashboard":
            try:
                console.print("[cyan]Launching the web dashboard...[/cyan]")
                subprocess.run(["streamlit", "run", "finance_tracker/app.py", "--server.baseUrlPath=/"], check=True)
            except FileNotFoundError:
                console.print("[red]Error: Streamlit is not installed or not in your PATH.[/red]")
                console.print("[yellow]Please install it with: pip install streamlit[/yellow]")
            except Exception as e:
                console.print(f"[red]An error occurred: {e}[/red]")
        elif menu_content == "Exit": # Changed from 'choice' to 'menu_content'
            console.print("[bold red]Exiting Finance Tracker. Goodbye![/bold red]")
            break

if __name__ == "__main__":
    main()

