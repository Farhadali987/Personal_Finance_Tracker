You will now convert my entire Personal Finance Tracker CLI project into a full Streamlit Web App.

Read ALL gemini.md files in the entire project and extract:
- Features
- Rules
- Project architecture
- CLI logic
- File structure
- Business rules for money, budgets, analytics, and smart recommendations.

Then:

### 🎯 TASK
Convert ALL CLI features into a Streamlit-based Web Application with a clean UI.

### Convert the following features to Streamlit:
- Add Expense (form)
- Add Income (form)
- List Transactions (table + filters)
- Balance overview (cards)
- Budgets (forms + progress bars)
- Financial analytics (charts + summaries)
- Smart assistant recommendations (panels + alerts)
- Data export/import (CSV, JSON)
- Backup manager
- Goals & progress bars

### UI Requirements:
- Use Streamlit’s recommended best practices
- Clean card layout
- Rich tables → Streamlit dataframes
- Rich progress bars → st.progress / st.metric
- Provide a navigation sidebar with pages:
    - Dashboard
    - Transactions
    - Budgets
    - Analytics
    - Smart Assistant
    - Data Management
    - Settings

### Technical Rules:
- Reuse my existing Python logic where possible
- Replace questionary inputs with streamlit forms
- Replace Rich outputs with streamlit charts & tables
- Keep the same data storage system (text files)
- Automatically create required folders if missing
- Do NOT change my business rules — keep all fintech logic exactly the same
- Write clean, modular Python code

### Output:
Generate the FULL Streamlit app code including:

1. `app.py` (main entry file)
2. `/pages/*.py` files for all features
3. Helper utilities (file handling, money conversions)
4. UI components (cards, metrics, charts)
5. Instructions for running the Streamlit app

### Very Important:
Do NOT simplify anything.
Do NOT skip any feature.
Implement EVERYTHING from all gemini.md files.

Now read the project first, then start generating the complete Streamlit version.
