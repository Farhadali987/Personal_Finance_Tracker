import questionary
from datetime import datetime
from rich.console import Console
from rich.table import Table
from rich.progress import Progress, BarColumn, TextColumn
from rich.text import Text
from rich.panel import Panel # Added import for Panel
from finance_tracker.utils import data_manager # Updated import

# Transaction categories (copied from transactions.py to avoid circular dependency for now)
EXPENSE_CATEGORIES = ["Food", "Transport", "Shopping", "Bills", "Entertainment", "Health", "Other"]
INCOME_CATEGORIES = ["Salary", "Freelance", "Business", "Investment", "Gift", "Other"]

def add_budget():
    """Adds or updates a monthly budget for a category."""
    console = Console()

    console.print(Panel(
        Text("Set Monthly Budget", justify="center", style="bold green"),
        border_style="blue"
    ))

    category = questionary.select(
        "Select a category for the budget:",
        choices=EXPENSE_CATEGORIES # Budgets are typically for expenses
    ).ask()

    if category is None: # User cancelled
        console.print("[red]Budget setting cancelled.[/red]")
        return

    try:
        amount_str = questionary.text(f"Enter monthly budget for {category} (e.g., 500.00):").ask()
        if amount_str is None: # User cancelled
            console.print("[red]Budget setting cancelled.[/red]")
            return
        amount = float(amount_str)
        amount_paisa = int(amount * 100)
    except (ValueError, TypeError):
        console.print("[red]Invalid amount. Please enter a number.[/red]")
        return

    # Store budget as: category,amount_paisa
    try:
        budgets = data_manager.load_budgets() # Use data_manager
        budgets[category] = amount_paisa

        data_manager.save_budgets(budgets) # Use data_manager
        
        # Display confirmation in a rich Panel
        confirmation_text = Text()
        confirmation_text.append("Budget set successfully!\n\n", style="bold green")
        confirmation_text.append(f"Category: {category}\n", style="yellow")
        confirmation_text.append(f"Amount: {amount:.2f}\n", style="green")

        console.print(Panel(
            confirmation_text,
            title="[bold green]Budget Confirmed[/bold green]",
            border_style="green"
        ))

    except IOError as e:
        console.print(f"[red]Error writing to file: {e}[/red]")

def load_monthly_transactions(year, month):
    """Loads transactions for a specific month and year."""
    monthly_expenses = {}
    all_transactions = data_manager.load_transactions() # Use data_manager
    
    for transaction in all_transactions:
        transaction_date = datetime.strptime(transaction["date"], "%Y-%m-%d")

        if transaction_date.year == year and transaction_date.month == month and transaction["type"] == "expense": # Ensure type is lowercase
            amount_paisa = transaction["amount_paisa"]
            category = transaction["category"]
            monthly_expenses[category] = monthly_expenses.get(category, 0) + amount_paisa
    return monthly_expenses

def view_budgets():
    """Displays current month's budgets and spending against them."""
    console = Console()
    current_year = datetime.now().year
    current_month = datetime.now().month

    budgets = data_manager.load_budgets() # Use data_manager
    monthly_expenses = load_monthly_transactions(current_year, current_month)

    if not budgets:
        console.print(Panel("[yellow]No budgets set yet.[/yellow]", title="[bold yellow]Budget Status[/bold yellow]", border_style="yellow"))
        return

    table = Table(title=f"[bold blue]Monthly Budgets ({datetime.now().strftime('%B %Y')})[/bold blue]")
    table.add_column("Category", style="cyan")
    table.add_column("Budget", style="magenta", justify="right")
    table.add_column("Spent", style="yellow", justify="right")
    table.add_column("Remaining", style="green", justify="right")
    table.add_column("Utilization", style="white", justify="left")
    table.add_column("Status", style="white")

    total_budget = 0
    total_spent = 0
    total_remaining = 0
    categories_over_budget = []

    for category, budget_paisa in budgets.items():
        spent_paisa = monthly_expenses.get(category, 0)
        remaining_paisa = budget_paisa - spent_paisa
        
        total_budget += budget_paisa
        total_spent += spent_paisa
        total_remaining += remaining_paisa

        budget_display = f"{budget_paisa / 100:.2f}"
        spent_display = f"{spent_paisa / 100:.2f}"
        remaining_display = f"{remaining_paisa / 100:.2f}"

        # Calculate utilization and status
        if budget_paisa > 0:
            utilization = (spent_paisa / budget_paisa) * 100
        else:
            utilization = 0

        status_text = ""
        color = "white"
        if utilization < 70:
            color = "green"
            status_text = "OK"
        elif 70 <= utilization <= 100:
            color = "yellow"
            status_text = "Warning"
        else:
            color = "red"
            status_text = "Overspent"
            categories_over_budget.append(category)

        # Progress bar
        bar_width = 10
        filled_bars = int((utilization / 100) * bar_width)
        empty_bars = bar_width - filled_bars
        progress_bar = Text(f"[{color}]{'█' * filled_bars}{' ' * empty_bars}[/]", style=f"on {color}")


        table.add_row(
            category,
            budget_display,
            spent_display,
            remaining_display,
            Text(f"{utilization:.1f}% ", style=color) + progress_bar,
            Text(status_text, style=color)
        )
    
    console.print(Panel(table, title="[bold blue]Budget Breakdown[/bold blue]", border_style="blue"))

    # Overall Summary
    overall_summary_text = Text()
    overall_summary_text.append("Overall Monthly Summary:\n", style="bold")
    overall_summary_text.append(f"Total Budget: [magenta]{total_budget / 100:.2f}[/magenta]\n")
    overall_summary_text.append(f"Total Spent: [yellow]{total_spent / 100:.2f}[/yellow]\n")
    overall_summary_text.append(f"Total Remaining: [green]{total_remaining / 100:.2f}[/green]\n")
    
    if total_budget > 0:
        overall_utilization = (total_spent / total_budget) * 100
    else:
        overall_utilization = 0
    
    overall_color = "green"
    if overall_utilization >= 70 and overall_utilization <= 100:
        overall_color = "yellow"
    elif overall_utilization > 100:
        overall_color = "red"
    
    overall_summary_text.append(f"Overall Utilization: [{overall_color}]{overall_utilization:.1f}%[/]")
    console.print(Panel(overall_summary_text, title="[bold blue]Overall Summary[/bold blue]", border_style="blue"))

    if categories_over_budget:
        over_budget_text = Text()
        over_budget_text.append("Categories Over Budget:\n", style="bold red")
        for cat in categories_over_budget:
            over_budget_text.append(f"- [red]{cat}[/red]\n")
        over_budget_text.append("[yellow]Consider adjusting your spending or re-evaluating your budget for these categories.[/yellow]")
        console.print(Panel(over_budget_text, title="[bold red]Alert![/bold red]", border_style="red"))

def budget_menu():
    """Provides a sub-menu for budget management."""
    while True:
        choice = questionary.select(
            "Budget Management:",
            choices=[
                "Set Budget",
                "View Budgets",
                "Back to Main Menu",
            ],
        ).ask()

        if choice == "Set Budget":
            add_budget()
        elif choice == "View Budgets":
            view_budgets()
        elif choice == "Back to Main Menu" or choice is None:
            break

if __name__ == "__main__":
    # For testing individual functions if needed
    budget_menu()
