
from pathlib import Path

import streamlit as st

from app_model.db import connect_database
from app_model.schema import create_user_table
from app_model.session import init_session, log_in, log_out
from app_model.users import get_user, login_user, register_user
from app_model.records import load_csv, count_records


st.set_page_config(page_title="RepoScope", layout="wide")

init_session()

# Connect to the database and create the users table
conn = connect_database()
create_user_table(conn)

# Automatically load repository data if the records table is missing or empty
csv_file = Path(__file__).parent / "DATA" / "raw.csv"

cur = conn.cursor()
cur.execute(
    "SELECT name FROM sqlite_master "
    "WHERE type='table' AND name='records'"
)
records_table_exists = cur.fetchone() is not None

if csv_file.exists():
    if not records_table_exists or count_records(conn) == 0:
        load_csv(conn, csv_file)
else:
    st.warning("Repository data file DATA/raw.csv was not found.")

st.title("RepoScope")
st.write("Explore and analyse GitHub repository data.")

if st.session_state["logged_in"]:
    st.success(f"You are logged in as {st.session_state['username']}.")
    st.write("Use the menu on the left to explore the application.")

    if st.button("Log out"):
        log_out()
        st.rerun()

else:
    login_tab, register_tab = st.tabs(["Log in", "Register"])

    with login_tab:
        with st.form("login_form"):
            username = st.text_input("Username")
            password = st.text_input("Password", type="password")
            submitted = st.form_submit_button("Log in")

        if submitted:
            ok, message = login_user(conn, username, password)

            if ok:
                user = get_user(conn, username.strip())
                log_in(user[1], user[3])
                st.rerun()
            else:
                st.error(message)

    with register_tab:
        with st.form("register_form"):
            new_name = st.text_input("Choose a username")
            new_password = st.text_input(
                "Choose a password (8+ characters)",
                type="password"
            )
            confirm = st.text_input("Confirm password", type="password")
            registered = st.form_submit_button("Register")

        if registered:
            if new_password != confirm:
                st.error("The two passwords do not match.")
            else:
                ok, message = register_user(
                    conn, new_name, new_password
                )

                if ok:
                    st.success(message)
                else:
                    st.error(message)

conn.close()
