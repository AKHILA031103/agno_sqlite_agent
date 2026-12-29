import os
import sqlite3
import streamlit as st
from dotenv import load_dotenv

from agent import MODEL_ID, create_agent
from db_tools import DEFAULT_DB_PATH, SQLiteToolkit

load_dotenv()

st.set_page_config(page_title="Agno + Gemini SQLite Agent", layout="wide")
st.title("Agno SQLite Agent")
st.caption(f"Model: `{MODEL_ID}` · Tools: `query_sql`, `insert_record`, `retrieve_records`")

with st.sidebar:
    st.header("Configuration")
    api_key = st.text_input(
        "Gemini API Key",
        value=os.getenv("GOOGLE_API_KEY", ""),
        type="password",
    )
    db_path = st.text_input("SQLite DB Path", value=DEFAULT_DB_PATH)

    if st.button("Reset Chat"):
        st.session_state.messages = []
        st.rerun()

if "messages" not in st.session_state:
    st.session_state.messages = []

tab_chat, tab_db = st.tabs(["Agent Chat", "SQLite Table Browser"])

with tab_chat:
    for msg in st.session_state.messages:
        with st.chat_message(msg["role"]):
            st.markdown(msg["content"])

    prompt = st.chat_input("Ask to insert, retrieve, or query notes (e.g., 'Insert a note on RAGAS')")
    if prompt:
        st.session_state.messages.append({"role": "user", "content": prompt})
        with st.chat_message("user"):
            st.markdown(prompt)

        with st.chat_message("assistant"):
            with st.spinner("Running agent..."):
                try:
                    agent = create_agent(db_path=db_path, api_key=api_key or None)
                    response = agent.run(prompt)
                    reply = response.content if hasattr(response, "content") else str(response)
                except Exception as exc:
                    reply = f"**Error:** {exc}"
            st.markdown(reply)
            st.session_state.messages.append({"role": "assistant", "content": reply})

with tab_db:
    toolkit = SQLiteToolkit(db_path=db_path)
    try:
        with sqlite3.connect(db_path) as conn:
            conn.row_factory = sqlite3.Row
            rows = [dict(r) for r in conn.execute("SELECT * FROM notes ORDER BY id DESC").fetchall()]
        st.dataframe(rows, use_container_width=True)
    except Exception as exc:
        st.warning(f"Could not read table: {exc}")
