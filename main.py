from pathlib import Path
 
import streamlit as st
 
from app_model.db import connect_database
from app_model.records import load_csv
from app_model.schema import create_user_table
from app_model.session import init_session, log_in, log_out
from app_model.users import get_user, login_user, register_user
 
st.set_page_config(page_title="CST1510 COVID Data App", layout="wide")
init_session()
 
conn = connect_database()
create_user_table(conn)
 
# A brand-new server (like Streamlit Cloud) has no app.db yet, so load the CSV the first time.
cur = conn.cursor()
cur.execute("SELECT name FROM sqlite_master WHERE type = 'table' AND name = 'records'")
if cur.fetchone() is None:
    load_csv(conn, Path(__file__).parent / "DATA" / "raw.csv")
 
st.title("CST1510 COVID Data App")
 
if st.session_state["logged_in"]:
    st.success(f"You are logged in as {st.session_state['username']}.")
    st.write("Use the menu on the left: **Data**, **Dashboard** and **Manage**.")
    if st.button("Log out"):
        log_out()
        st.rerun()
else:
    login_tab, register_tab = st.tabs(["Log in", "Register"])
 
    with login_tab:
        with st.form("login_form"):
            username = st.text_input("Username")
            password = st.text_input("Password", type="password")
            login_clicked = st.form_submit_button("Log in")
        if login_clicked:
            ok, message = login_user(conn, username, password)
            if ok:
                user = get_user(conn, username.strip())     # (id, username, hash, role)
                log_in(user[1], user[3])
                st.rerun()
            else:
                st.error(message)
 
    with register_tab:
        with st.form("register_form"):
            new_username = st.text_input("Choose a username")
            new_password = st.text_input("Choose a password (8+ characters)", type="password")
            confirm = st.text_input("Confirm password", type="password")
            register_clicked = st.form_submit_button("Register")
        if register_clicked:
            if new_password != confirm:
                st.error("The two passwords do not match.")
            else:
                ok, message = register_user(conn, new_username, new_password)
                if ok:
                    st.success(message)
                else:
                    st.error(message)
 
conn.close()
 