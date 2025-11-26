# Instructions to Run the Streamlit Application

To run the Streamlit application, please follow these steps:

1.  **Navigate to the Streamlit application directory:**
    ```bash
    cd streamlit_app
    ```

2.  **Install the required Python dependencies:**
    If you are using `pip`:
    ```bash
    pip install streamlit pandas plotly
    ```
    If you are using `uv` (as indicated in the original project's `GEMINI.md`):
    ```bash
    uv pip install streamlit pandas plotly
    ```
    *Note: If you encounter issues with `uv`, you can fall back to `pip`.*

3.  **Run the Streamlit application:**
    ```bash
    streamlit run app.py
    ```

4.  **Access the application:**
    Once you run the command, Streamlit will typically open a new tab in your web browser with the application running. If it doesn't, it will provide you with a local URL (e.g., `http://localhost:8501`) that you can copy and paste into your browser.

Enjoy using your Personal Finance Tracker Web App!