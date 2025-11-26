import questionary
from datetime import datetime, timedelta
from rich.console import Console
from rich.table import Table
from rich.text import Text
from rich.panel import Panel
from rich.columns import Columns # Added import for Columns
from rich.rule import Rule # Added import for Rule

from finance_tracker.utils import data_manager # Updated import
from features.budgets.budgets import load_monthly_transactions # Load monthly expenses from budgets module

console = Console()

def get_month_days(year, month):
    """Returns the number of days in a given month and year."""
    if month == 12:
        return (datetime(year + 1, 1, 1) - datetime(year, month, 1)).days
    return (datetime(year, month + 1, 1) - datetime(year, month, 1)).days

def daily_financial_check():
    """Provides a daily financial overview, including spending, budget, and alerts."""
    today = datetime.now()
    current_year = today.year
    current_month = today.month
    current_day = today.day

    all_transactions = data_manager.load_transactions() # Updated to use data_manager

    today_spending_paisa = 0
    large_transactions = []
    
    # Filter for today's expenses
    for transaction in all_transactions:
        transaction_date = datetime.strptime(transaction["date"], "%Y-%m-%d")

        if transaction_date.year == current_year and transaction_date.month == current_month and \
           transaction_date.day == current_day and transaction["type"] == "expense": # Ensure type is lowercase
            amount_paisa = transaction["amount_paisa"]
            today_spending_paisa += amount_paisa
            if amount_paisa > 0: # Placeholder for large transaction threshold, e.g., > 20% of monthly income.
                # For now, let's consider any single transaction over 10000 paisa (Rs 100) as potentially "large" 
                if amount_paisa > 10000: 
                    large_transactions.append({"category": transaction["category"], "amount": amount_paisa / 100})


    # Calculate daily budget
    budgets = data_manager.load_budgets() # Updated to use data_manager
    total_monthly_budget_paisa = sum(budgets.values())
    
    days_in_month = get_month_days(current_year, current_month)
    daily_budget_paisa = total_monthly_budget_paisa / days_in_month if days_in_month > 0 else 0

    remaining_daily_budget_paisa = daily_budget_paisa - today_spending_paisa

    # Get monthly expenses for budget alerts
    monthly_expenses = load_monthly_transactions(current_year, current_month)

    # Prepare alerts
    alerts = []
    for category, budget_paisa in budgets.items():
        spent_paisa = monthly_expenses.get(category, 0)
        if budget_paisa > 0:
            utilization = (spent_paisa / budget_paisa) * 100
            if utilization > 80:
                alerts.append(f"[yellow]• {category} category at {utilization:.0f}% budget ({spent_paisa / 100:.2f} / {budget_paisa / 100:.2f})[/yellow]")
            if utilization > 100:
                alerts.append(f"[red]• {category} category is over budget! ({spent_paisa / 100:.2f} / {budget_paisa / 100:.2f})[/red]")
    
    for lt in large_transactions:
        alerts.append(f"[yellow]• Large transaction detected: {lt['amount']:.2f} ({lt['category']})[/yellow]")

    # Display using Rich Panels and Columns
    overview_content = Columns(
        [
            Text(f"Today's Spending: [magenta]{today_spending_paisa / 100:.2f}[/magenta]", justify="left"),
            Text(f"Daily Budget: [green]{daily_budget_paisa / 100:.2f}[/] {'✅' if today_spending_paisa <= daily_budget_paisa else '❌'}", justify="left"),
            Text(f"Remaining: [green]{remaining_daily_budget_paisa / 100:.2f}[/]", justify="left"),
        ]
    )

    alerts_panel_content = Text("")
    if alerts:
        alerts_panel_content = Text("[bold yellow]⚠️  Alerts:[/bold yellow]\n") + Text("\n".join(alerts))
    
    tip_text = Text("[italic]💡 Tip: Keep an eye on your spending! Every penny counts.[/italic]", justify="center")

    console.print(Panel(
        Text(f"📊 Daily Financial Check ({today.strftime('%b %d, %Y')})\n", style="bold blue", justify="center") +
        Rule(style="blue") +
        overview_content +
        Rule(style="blue") +
        alerts_panel_content +
        Rule(style="blue") +
        tip_text,
        title="[bold green]Smart Assistant Report[/bold green]",
        border_style="blue",
        expand=True
    ))

def smart_recommendations():
    console.print(Panel("[yellow]This feature is under development and will be available soon![/yellow]", title="[bold yellow]Feature Coming Soon[/bold yellow]", border_style="yellow"))

def spending_alerts_system():
    console.print(Panel("[yellow]This feature is under development and will be available soon![/yellow]", title="[bold yellow]Feature Coming Soon[/bold yellow]", border_style="yellow"))

def savings_opportunities():
    console.print(Panel("[yellow]This feature is under development and will be available soon![/yellow]", title="[bold yellow]Feature Coming Soon[/bold yellow]", border_style="yellow"))

def set_financial_goals():
    console.print(Panel("[yellow]This feature is under development and will be available soon![/yellow]", title="[bold yellow]Feature Coming Soon[/bold yellow]", border_style="yellow"))

def track_financial_goals():
    console.print(Panel("[yellow]This feature is under development and will be available soon![/yellow]", title="[bold yellow]Feature Coming Soon[/bold yellow]", border_style="yellow"))

def smart_assistant_menu():
    """Provides a sub-menu for smart assistant features."""
    while True:
        choice = questionary.select(
            "Smart Financial Assistant:",
            choices=[
                "Daily Financial Check",
                "Smart Recommendations",
                "Spending Alerts System",
                "Savings Opportunities",
                "Set Financial Goals",
                "Track Financial Goals",
                "Back to Main Menu",
            ],
        ).ask()

        if choice == "Daily Financial Check":
            daily_financial_check()
        elif choice == "Smart Recommendations":
            smart_recommendations()
        elif choice == "Spending Alerts System":
            spending_alerts_system()
        elif choice == "Savings Opportunities":
            savings_opportunities()
        elif choice == "Set Financial Goals":
            set_financial_goals()
        elif choice == "Track Financial Goals":
            track_financial_goals()
        elif choice == "Back to Main Menu" or choice is None:
            break

if __name__ == "__main__":
    smart_assistant_menu()
