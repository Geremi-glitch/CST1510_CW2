
import os
import streamlit as st
import pandas as pd

from app_model.ai import ask_ai, AI_PROVIDER
from app_model.db import connect_database
from app_model.records import get_all_records
from app_model.session import require_login


def find_api_key():
    """Find the AI API key stored privately."""
    key = os.environ.get("AI_API_KEY")

    if not key:
        try:
            key = st.secrets.get("AI_API_KEY")
        except Exception:
            key = None

    return key


# Protect this page so only logged-in users can access it
require_login()

st.title("Ask AI")
st.write("Ask questions about the GitHub repository dataset.")

api_key = find_api_key()

if not api_key:
    st.warning(
        "No API key found. Add your Groq API key to "
        ".streamlit/secrets.toml to use this feature."
    )
    st.stop()

# Load the dataset from the database
conn = connect_database()
records = get_all_records(conn)
conn.close()

df = pd.DataFrame(records)

if df.empty:
    st.warning("There is no data available to ask questions about.")
    st.stop()

st.success("AI assistant is ready!")

# Store conversation history during the session
if "chat_history" not in st.session_state:
    st.session_state.chat_history = []

# Display previous messages
for message in st.session_state.chat_history:
    with st.chat_message(message["role"]):
        st.write(message["content"])

# Let the user ask a question
question = st.chat_input("Ask something about your data...")

if question:
    st.session_state.chat_history.append(
        {"role": "user", "content": question}
    )

    with st.chat_message("user"):
        st.write(question)

    with st.chat_message("assistant"):
        with st.spinner("Thinking..."):
            answer = ask_ai(
                question,
                df,
                api_key=api_key,
                history=st.session_state.chat_history[:-1],
            )
            st.write(answer)

    st.session_state.chat_history.append(
        {"role": "assistant", "content": answer}
    )

# Clear the conversation
if st.button("Clear chat"):
    st.session_state.chat_history = []
    st.rerun()
