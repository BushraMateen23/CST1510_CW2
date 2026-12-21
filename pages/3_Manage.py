import streamlit as st

from app_model.db import connect_database
from app_model.records import (add_record, check_new_row, country_exists, delete_record,
                               get_columns, get_record, update_record)
from app_model.session import require_login

st.set_page_config(page_title="Manage", layout="wide")
require_login()

st.title("Manage records")
st.caption("Find a row's row_id on the Data page.")
conn = connect_database()

NUMBER_COLUMNS = ["cases", "deaths", "population"]

# ---- CREATE -------------------------------------------------------------
st.subheader("Add a country")
with st.form("add_form", clear_on_submit=True):
    country = st.text_input("Country")
    continent = st.text_input("Continent")
    cases = st.number_input("Cases", min_value=0, step=1)
    deaths = st.number_input("Deaths", min_value=0, step=1)
    population = st.number_input("Population", min_value=0, step=1)
    add_clicked = st.form_submit_button("Add")
if add_clicked:
    problem = check_new_row(country, int(cases), int(deaths))
    if problem is not None:
        st.error(problem)
    elif country_exists(conn, country.strip()):
        st.error(f"{country.strip()} is already in the data. Use 'Change a value' instead.")
    else:
        try:
            add_record(conn, {
                "country": country.strip(),
                "continent": continent.strip(),
                "cases": int(cases),
                "deaths": int(deaths),
                "population": int(population),
            })
            st.success(f"Added {country.strip()}.")
        except Exception as error:
            st.error(f"Could not add the row: {error}")

# ---- UPDATE -------------------------------------------------------------
st.subheader("Change a value")
update_id = st.number_input("row_id to change", min_value=1, step=1, key="update_id")
update_column = st.selectbox("Column", get_columns(conn))
if update_column in NUMBER_COLUMNS:
    new_value = st.number_input("New value", min_value=0, step=1, key="new_number")
else:
    new_value = st.text_input("New value", key="new_text")
if st.button("Update"):
    if update_column in NUMBER_COLUMNS:
        new_value = int(new_value)
    try:
        changed = update_record(conn, int(update_id), update_column, new_value)
        if changed == 1:
            st.success("Updated.")
        else:
            st.error("No row has that row_id.")
    except Exception as error:
        st.error(f"Could not update the row: {error}")

# ---- DELETE -------------------------------------------------------------
st.subheader("Delete a row")
delete_id = st.number_input("row_id to delete", min_value=1, step=1, key="delete_id")

# show the row first, so the wrong row is not deleted by accident
preview = get_record(conn, int(delete_id))
if preview.empty:
    st.warning("No row has that row_id.")
else:
    st.write("You are about to delete this row:")
    st.dataframe(preview, hide_index=True)

sure = st.checkbox("I am sure")
if st.button("Delete"):
    if not sure:
        st.error("Tick 'I am sure' first.")
    else:
        try:
            if delete_record(conn, int(delete_id)) == 1:
                st.success("Deleted.")
            else:
                st.error("No row has that row_id.")
        except Exception as error:
            st.error(f"Could not delete the row: {error}")

conn.close()
