import os
from typing import Optional
from dotenv import load_dotenv
from agno.agent import Agent
from agno.models.google import Gemini

from db_tools import DEFAULT_DB_PATH, build_sqlite_tools

load_dotenv()

MODEL_ID = "gemini-3.5-flash-lite"

SYSTEM_INSTRUCTIONS = """
You are a SQLite database assistant.
Available tools:
- insert_record(title, content, category): Add a new note to the `notes` table.
- retrieve_records(record_id, category, search_text, limit): Fetch notes using filters.
- query_sql(sql, params): Run read-only SELECT or PRAGMA queries against SQLite.

Rules:
1. Always use tools for database operations; never fabricate rows.
2. Prefer retrieve_records for standard lookups and query_sql for aggregations or schema checks.
3. Confirm inserted IDs and summarize returned records clearly.
""".strip()


def create_agent(
    db_path: str = DEFAULT_DB_PATH,
    api_key: Optional[str] = None,
) -> Agent:
    key = api_key or os.getenv("GOOGLE_API_KEY")
    if not key:
        raise ValueError("GOOGLE_API_KEY is missing. Set it in .env or the Streamlit sidebar.")

    model = Gemini(id=MODEL_ID, api_key=key)
    return Agent(
        name="SQLite Assistant",
        model=model,
        tools=build_sqlite_tools(db_path=db_path),
        instructions=SYSTEM_INSTRUCTIONS,
        markdown=True,
    )
