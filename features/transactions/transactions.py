import questionary
from datetime import datetime
from rich.console import Console
from rich.table import Table
from rich.panel import Panel # Added import for Panel
from rich.text import Text # Added import for Text
from finance_tracker.utils import data_manager # Updated import
import uuid # Added import for unique IDs

# Transaction categories
EXPENSE_CATEGORIES = ["Food", "Transport", "Shopping", "Bills", "Entertainment", "Health", "Other"]
INCOME_CATEGORIES = ["Salary", "Freelance", "Business", "Investment", "Gift", "Other"]

def add_transaction():
    """Adds a new transaction to the database."""
    console = Console()

    console.print(Panel(
        Text("Enter Transaction Details", justify="center", style="bold green"),
        border_style="blue"
    ))

    transaction_type = questionary.select(
        "What is the transaction type?",
        choices=["Expense", "Income"],
    ).ask()

    if transaction_type is None: # User cancelled
        console.print("[red]Transaction cancelled.[/red]")
        return

    if transaction_type == "Expense":
        category = questionary.select(
            "Select a category:",
            choices=EXPENSE_CATEGORIES
        ).ask()
    else:
        category = questionary.select(
            "Select a category:",
            choices=INCOME_CATEGORIES
        ).ask()
    
    if category is None: # User cancelled
        console.print("[red]Transaction cancelled.[/red]")
        return

    try:
        amount_str = questionary.text("Enter the amount:").ask()
        if amount_str is None: # User cancelled
            console.print("[red]Transaction cancelled.[/red]")
            return
        amount = float(amount_str)
        amount_paisa = int(amount * 100)
    except (ValueError, TypeError):
        console.print("[red]Invalid amount. Please enter a number.[/red]")
        return

    description = questionary.text("Enter a description:").ask()
    if description is None: # User cancelled
        console.print("[red]Transaction cancelled.[/red]")
        return
    date = datetime.now().strftime("%Y-%m-%d")

    # Load existing transactions
    transactions = data_manager.load_transactions()
    
    # Create new transaction dictionary
    new_transaction = {
        "id": str(uuid.uuid4()), # Assign a unique ID
        "date": date,
        "type": transaction_type.lower(), # Store as lowercase for consistency
        "category": category,
        "amount_paisa": amount_paisa,
        "description": description
    }
    transactions.append(new_transaction)

    try:
        data_manager.save_transactions(transactions) # Save all transactions
        
        # Display confirmation in a rich Panel
        confirmation_text = Text()
        confirmation_text.append("Transaction added successfully!\n\n", style="bold green")
        confirmation_text.append(f"Date: {new_transaction['date']}\n", style="cyan")
        confirmation_text.append(f"Type: {new_transaction['type'].capitalize()}\n", style="magenta")
        confirmation_text.append(f"Category: {new_transaction['category']}\n", style="yellow")
        confirmation_text.append(f"Amount: {amount:.2f}\n", style="green")
        confirmation_text.append(f"Description: {new_transaction['description']}\n", style="white")

        console.print(Panel(
            confirmation_text,
            title="[bold green]Transaction Confirmed[/bold green]",
            border_style="green"
        ))

    except IOError as e:
        console.print(f"[red]Error writing to file: {e}[/red]")

def list_transactions():
    """Lists all transactions from the database."""
    console = Console()
    table = Table(title="All Transactions")

    table.add_column("Date", style="cyan")
    table.add_column("Type", style="magenta")
    table.add_column("Category", style="yellow")
    table.add_column("Amount", style="green", justify="right")
    table.add_column("Description", style="white")

    transactions = data_manager.load_transactions() # Updated to use data_manager
    if not transactions:
        console.print(Panel("[yellow]No transactions found.[/yellow]", title="[bold yellow]Transaction List[/bold yellow]", border_style="yellow"))
        return

    total_income = 0
    total_expense = 0

    for t in transactions:
        amount = float(t["amount_paisa"]) / 100
        table.add_row(t["date"], t["type"].capitalize(), t["category"], f"{amount:.2f}", t["description"]) # Capitalize type for display
        
        if t["type"].lower() == "income":
            total_income += amount
        else:
            total_expense += amount
            
    console.print(table)

    # Add summary below the table
    balance = total_income - total_expense
    balance_style = "bold green" if balance >= 0 else "bold red"

    console.print(Panel(
        Text(f"Total Income: {total_income:.2f}\n", style="bold green") +
        Text(f"Total Expense: {total_expense:.2f}\n", style="bold red") +
        Text(f"Current Balance: {balance:.2f}", style=balance_style),
        title="[bold blue]Financial Summary[/bold blue]",
        border_style="blue"
    ))

