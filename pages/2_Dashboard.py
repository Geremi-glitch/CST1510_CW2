
import streamlit as st

from app_model.db import connect_database
from app_model.records import get_all_records
from app_model.session import require_login

st.set_page_config(page_title="Dashboard", layout="wide")
require_login()

st.title("RepoScope Dashboard")

conn = connect_database()
df = get_all_records(conn)
conn.close()

if df.empty:
    st.info("The database is empty. Run load_data.py first.")
    st.stop()

# Choose what to analyse
text_columns = list(df.select_dtypes(exclude="number").columns)
number_columns = [
    column
    for column in df.select_dtypes("number").columns
    if column != "row_id"
]

category = st.sidebar.selectbox(
    "Group by (text column)",
    text_columns
)

value = st.sidebar.selectbox(
    "Measure (number column)",
    number_columns
)

# Filter the data
choices = sorted(df[category].dropna().unique())

chosen = st.sidebar.multiselect(
    f"Show these {category} values",
    choices,
    default=choices
)

df = df[df[category].isin(chosen)].dropna(subset=[value])

if df.empty:
    st.warning("No rows match these filters.")
    st.stop()

# Display important numbers
col1, col2, col3 = st.columns(3)

col1.metric("Repositories", len(df))
col2.metric(f"Average {value}", round(df[value].mean(), 2))
col3.metric(f"Highest {value}", df[value].max())

# Display charts
left, right = st.columns(2)

left.subheader(f"Repositories by {category}")
left.bar_chart(df[category].value_counts())

right.subheader(f"Average {value} by {category}")
right.bar_chart(df.groupby(category)[value].mean())

st.subheader(f"Repository {value} comparison")
st.line_chart(df[value].reset_index(drop=True))
