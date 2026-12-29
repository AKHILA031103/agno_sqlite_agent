# Agno + Gemini SQLite Agent

An Agno agent using `gemini-3.5-flash-lite` with SQLite CRUD tools (`query_sql`, `insert_record`, `retrieve_records`) and a Streamlit frontend.

## Setup

```bash
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env             # Add your GOOGLE_API_KEY
streamlit run app.py
```
