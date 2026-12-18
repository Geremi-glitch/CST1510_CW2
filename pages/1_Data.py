
import streamlit as st

from app_model.db import connect_database
from app_model.records import (
    count_records,
    get_all_records,
    get_columns,
    search_records
)
from app_model.session import require_login

st.set_page_config(page_title="Data", layout="wide")
require_login()

st.title("Repository Data")

conn = connect_database()

try:
    df = get_all_records(conn)
except Exception:
    st.info("No data found. Run load_data.py first.")
    st.stop()

# Search the repository data
left, right = st.columns([1, 2])

search_column = left.selectbox(
    "Search in column",
    get_columns(conn)
)

search_text = right.text_input("Search for")

if search_text:
    df = search_records(conn, search_column, search_text)

# Sort the results
if not df.empty:
    sort_column = st.selectbox("Sort by", df.columns)
    largest_first = st.checkbox("Largest first", value=True)

    df = df.sort_values(
        sort_column,
        ascending=not largest_first
    )

st.caption(f"Showing {len(df)} of {count_records(conn)} repositories")

st.dataframe(df, hide_index=True)

conn.close()
