## Credit Scoring UI (Upload Excel/SQL and View in Browser)

This project includes a small browser UI that lets you:

- Upload **Excel** (`.xlsx`) or **CSV** (`.csv`) and view the full table
- Optionally upload a **SQLite** database (`.db` / `.sqlite`) and run a SQL query
- See dataset summary, missing values, and **TARGET meaning (choose what 1 means)** + class distribution

### Run the UI

Install dependencies:

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

Start the app:

```bash
streamlit run app.py
```

Then open the URL Streamlit prints in your terminal (usually `http://localhost:8501`).

