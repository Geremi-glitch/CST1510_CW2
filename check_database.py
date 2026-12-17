
"""Check the Week 10 database functions."""

import tempfile
from pathlib import Path

from app_model.db import connect_database
from app_model.schema import create_user_table
from app_model.users import register_user, login_user, get_user
from app_model.records import (
    load_csv, count_records, get_all_records,
    search_records, add_record, update_record, delete_record
)

csv_file = Path(__file__).parent / "DATA" / "raw.csv"

with tempfile.TemporaryDirectory() as folder:
    conn = connect_database(Path(folder) / "test.db")
    create_user_table(conn)

    # Test user registration and login
    registered = register_user(conn, "test_student", "password123")
    duplicate = register_user(conn, "test_student", "password123")
    correct_login = login_user(conn, "test_student", "password123")
    wrong_login = login_user(conn, "test_student", "wrongpassword")

    user = get_user(conn, "test_student")
    password_is_hashed = user[2] != "password123"

    # Test repository data
    loaded = load_csv(conn, csv_file)
    original_count = count_records(conn)

    df = get_all_records(conn)
    text_column = df.select_dtypes(exclude="number").columns[0]
    sample = str(df[text_column].dropna().iloc[0])[:3]

    search_result = search_records(conn, text_column, sample)

    # Test adding, updating and deleting a record
    add_record(conn, {text_column: "TEST ROW"})
    new_id = int(get_all_records(conn).iloc[-1]["row_id"])

    updated = update_record(conn, new_id, text_column, "UPDATED ROW")
    deleted = delete_record(conn, new_id)

    checks = [
        (registered[0], "Registration works"),
        (not duplicate[0], "Duplicate username is refused"),
        (correct_login[0], "Correct password is accepted"),
        (not wrong_login[0], "Incorrect password is refused"),
        (password_is_hashed, "Password is stored as a hash"),
        (loaded >= 50, "At least 50 repository records loaded"),
        (len(search_result) > 0, "Repository search works"),
        (updated == 1, "Updating a record works"),
        (deleted == 1, "Deleting a record works"),
        (count_records(conn) == original_count, "Record count restored after deletion"),
    ]

    for passed, description in checks:
        print(("PASS" if passed else "FAIL") + " - " + description)

    print("\nAll checks passed!" if all(x[0] for x in checks)
          else "\nSome checks failed. Review the results.")

    conn.close()
